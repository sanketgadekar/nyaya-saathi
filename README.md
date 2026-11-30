# Nyaya Saathi v2: free legal help in 11 Indian languages

A web app (works as an installable phone app) that helps people who cannot afford a lawyer.

| Tool | What it does |
|---|---|
| **Bail help** | Upload an FIR photo or PDF, check and correct what was read, see Section 479 eligibility, get a court-ready bail application as PDF. A no-photo quick check is also included. |
| **FIR explainer** | Explains every charge in simple words: punishment, bailable or not, urgency. Facts come from a legal database, not from the AI. |
| **My rights** | Rights that apply to your situation, with section numbers and what to do right now. |
| **Legal chat** | Ask in any Indian language, even Hindi typed in English letters. Voice input and read-aloud. Shows which laws the answer was based on. |
| **Document drafter** | 9 document types (bail, anticipatory bail, RTI, consumer complaint, police complaint, domestic violence complaint, maintenance, legal notice, affidavit) as PDF. |
| **Legal aid finder** | Nearest legal aid office plus national helplines, with a script of what to say on the call. |
| **Court reminders** | WhatsApp reminders 7, 3 and 1 day before a hearing. |

---

## 1. How it all works (plain English)

Think of a restaurant.

```
 PHONE / BROWSER                     YOUR SERVER                         OTHER SERVICES
┌───────────────────┐   API calls   ┌──────────────────────┐   ┌─────────────────────────────┐
│ Frontend          │ ────────────► │ Backend (FastAPI)    │──►│ Groq: the AI (reads images, │
│ Next.js           │  (HTTP/JSON)  │ the kitchen          │   │ writes text, translates)    │
│ the dining room   │ ◄──────────── │                      │──►│ Supabase: database (optional)│
└───────────────────┘               │  • legal knowledge   │──►│ Twilio: WhatsApp (optional) │
                                    │  • bail calculator   │   └─────────────────────────────┘
                                    │  • PDF maker         │
                                    │  • daily scheduler   │
                                    └──────────────────────┘
```

* **Frontend** (`frontend/`): what people see and tap. It cannot do the real work or keep secrets.
* **API**: the waiter. The frontend sends a request such as `POST /api/rights` with the user's text; the backend does the work and sends JSON back. The frontend must never hold the AI key (anyone could steal it), which is why an API exists.
* **Backend** (`backend/`): holds the secret keys, the legal data, the calculators and the AI calls.
* **Groq**: the AI service. It reads FIR photos and writes explanations. Free key.
* **Knowledge base**: JSON files with offences (IPC and BNS), rights, bail provisions and Supreme Court cases. The app searches these first and gives the AI only what it found (this is called RAG). The AI is told to cite nothing else, and a **citation guard** double-checks the answer.
* **LangGraph**: runs the bail application as a fixed sequence of steps (read FIR, choose law, find law, calculate, draft, verify, translate, PDF) so you can see each step.
* **Supabase** (optional): a cloud database. It is used for only one thing: **storing court reminders** (CNR, phone, hearing date), so they survive restarts. If you do not set it up, a local SQLite file is used instead and everything still works. Use Supabase when you deploy on a host whose disk is wiped on every restart (Render free plan).
* **Twilio** (optional): sends the WhatsApp messages. Without it the messages are only printed in the server log ("dry-run"), which is perfect for testing.

### Safety design (what makes v2 trustworthy)
* **Never guesses.** If a section is not in the legal data, eligibility says "cannot be calculated". It never assumes a default sentence or a default charge.
* **Human check before drafting.** After reading the FIR you review and correct every field.
* **Law chosen by the offence date**: before 1 July 2024 is IPC/CrPC, after is BNS/BNSS. If no date exists it says it assumed.
* **Citation guard.** Any section in an AI draft that was not in the retrieved law is flagged for the lawyer.
* **Privacy.** Uploads are deleted right after processing, PDFs expire after 30 minutes, filenames are random.

---

## 2. Project structure

```
nyaya-saathi/
├── backend/
│   ├── app/
│   │   ├── main.py              app start, CORS, scheduler
│   │   ├── config.py            all settings (read from .env)
│   │   ├── schemas.py           request formats
│   │   ├── deps.py              rate limiting
│   │   ├── api/routes/          HTTP endpoints (one file per area)
│   │   ├── core/                shared building blocks
│   │   │   ├── llm/             Groq client with retries
│   │   │   ├── ocr/             FIR reader (vision model)
│   │   │   ├── rag/             knowledge base: exact + keyword + optional vector search
│   │   │   ├── legal/           section parser, IPC/BNS router, citation guard
│   │   │   ├── pdf/             PDF engine (Indian scripts)
│   │   │   ├── translation/     translator
│   │   │   ├── storage/         reminders: SQLite or Supabase
│   │   │   ├── notify/          WhatsApp (Twilio)
│   │   │   └── utils/           safe uploads, images, temp files
│   │   ├── features/            one folder per tool
│   │   │   ├── bail/            calculator, LangGraph pipeline, background jobs
│   │   │   ├── fir_explainer/ rights/ chat/ documents/ legal_aid/ reminders/
│   │   ├── data/                offences, rights, provisions, precedents, legal aid (JSON)
│   │   └── assets/fonts/        Noto fonts for PDFs
│   ├── scripts/                 download_fonts.py, validate_data.py
│   ├── tests/                   24 automated tests
│   ├── requirements*.txt  Dockerfile  .env.example
├── frontend/                    Next.js + Tailwind (pages/, components/, lib/)
├── supabase/schema.sql          run once if you use Supabase
├── docker-compose.yml  render.yaml  .github/workflows/ci.yml
```

---

## 3. Run it on your computer

You need **Python 3.11+** and **Node.js 18+**. Get a free AI key at <https://console.groq.com> (API Keys).

### Backend (terminal 1)
```bash
cd backend
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt      # add  -r requirements-extras.txt  for ChromaDB, Supabase, Twilio
cp .env.example .env                 # Windows: copy .env.example .env
```
Open `backend/.env` and set `GROQ_API_KEY=your_key`. Then:
```bash
python scripts/download_fonts.py     # only if app/assets/fonts is empty (needed for Hindi etc. PDFs)
uvicorn app.main:app --reload --port 8000
```
Check <http://localhost:8000/api/health> (shows what is configured) and <http://localhost:8000/docs> (try every endpoint).

### Frontend (terminal 2)
```bash
cd frontend
cp .env.example .env.local           # Windows: copy .env.example .env.local
npm install
npm run dev
```
Open <http://localhost:3000>.

### Or with Docker
```bash
cp backend/.env.example backend/.env     # add GROQ_API_KEY
docker compose up --build
```

### Run the tests (no API key needed, the AI is mocked)
```bash
cd backend && pip install -r requirements-dev.txt && pytest -q
python scripts/validate_data.py          # after editing any JSON in app/data
```

---

## 4. Turn on the optional parts

**Supabase for reminders**
1. Create a free project at <https://supabase.com>.
2. SQL Editor: paste `supabase/schema.sql` and run it.
3. Project Settings > API: copy the *Project URL* and the **service_role** key into `.env` as `SUPABASE_URL` and `SUPABASE_KEY`. Also `pip install -r requirements-extras.txt`. Restart. `/api/health` now shows `"reminder_storage": "supabase"`.

**WhatsApp with Twilio**
1. Create a Twilio account and open the WhatsApp Sandbox (Messaging > Try it out).
2. Each person (including you) must first send the "join ..." code to the sandbox number.
3. Put `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_WHATSAPP_FROM` (sandbox number) in `.env`. `/api/health` shows `"whatsapp": "twilio"`. For real users you need an approved WhatsApp sender (Twilio explains the steps).
4. Test without waiting a day: set `ADMIN_TOKEN` in `.env`, then call `POST /api/reminders/run` with header `X-Admin-Token`.

**Semantic search with ChromaDB**: `pip install -r requirements-extras.txt`, keep `RAG_BACKEND=auto`. The first start downloads a small model (about 80 MB). Without it, exact and keyword search are used, which works well for this size of data.

---

## 5. Put it online (free tiers)

1. **Backend on Render**: push to GitHub, Render > New > Blueprint, pick the repo (it reads `render.yaml`). Set `GROQ_API_KEY` and `CORS_ORIGINS` (your Vercel address). The free server sleeps when idle, so the first request after a pause takes about a minute.
2. **Frontend on Vercel**: import the repo, set *Root Directory* to `frontend`, add env var `NEXT_PUBLIC_API_URL` = your Render address (no trailing slash). Deploy, then put the Vercel address in Render's `CORS_ORIGINS`.
3. Run **one** backend process only (bail jobs are kept in memory). For scale, move jobs to Redis.

---

## 6. API summary (full interactive list at `/docs`)

| Method and path | Purpose |
|---|---|
| `GET /api/health` | status of every component |
| `POST /api/bail/extract` | read an FIR (image or PDF) for the user to review |
| `POST /api/bail/preview` | check which sections we recognise |
| `POST /api/bail/eligibility` | quick check with typed sections |
| `POST /api/bail/jobs` and `GET /api/bail/jobs/{id}` | start drafting, poll live progress |
| `POST /api/bail/application` | same as jobs but waits for the result |
| `POST /api/fir/explain` | FIR image to charge-by-charge explanation |
| `POST /api/rights`, `POST /api/chat` | rights and chat |
| `GET /api/documents/types`, `POST /api/documents/draft` | documents |
| `POST /api/legal-aid` | legal aid finder |
| `POST /api/reminders`, `DELETE /api/reminders/{id}?phone=` | reminders |
| `GET /api/download/{id}` | PDF download (expires after 30 minutes) |

---

## 7. Important: accuracy and limits

* **Verify the legal data.** The section numbers, punishments and bailable flags in `app/data/*.json` were prepared with care but **must be checked against the official bare acts (and updated amendments) by a lawyer before real people rely on them**. Edit the JSON freely (to add offences, copy an existing entry), run `python scripts/validate_data.py`, restart. The Supreme Court citations should be verified as well.
* The legal aid phone numbers marked "please confirm" were carried over from your old project and are unverified. National helplines (112, 15100, 181, 1098, 1930, 14454) are included.
* The data covers about 28 common offences, not the whole IPC/BNS. Unknown sections are reported as unknown and never guessed.
* **Reminders**: the official eCourts site uses a captcha, so the hearing date is entered by the user (optionally via a third-party API set in `CASE_STATUS_API_URL`).
* Section 479 is computed by the rules in `calculator.py`. Multiple offences in one case, delay by the accused and court discretion are explained as caveats, but a lawyer must confirm.
* This tool gives legal information, not legal advice.

## 8. Troubleshooting

| Problem | Fix |
|---|---|
| "GROQ_API_KEY is not set" | Add the key to `backend/.env`, restart the backend |
| "model not available" (404) | Groq retires models often. Open http://localhost:8000/api/health/ai, copy a current model name that accepts images (see console.groq.com/docs/vision) into `GROQ_VISION_MODEL` in `.env` (several names allowed, comma separated), restart |
| "Invalid API Key" (401) | Re-copy the key into `.env` as `GROQ_API_KEY=gsk_...` (no quotes, spaces or comments). **Fully restart** the server: `--reload` does not notice `.env` changes. On Windows also run `$env:GROQ_API_KEY` in PowerShell: if it prints something, that old value overrides `.env`; clear it with `Remove-Item Env:GROQ_API_KEY` |
| Frontend says "Cannot reach the server" | Backend not running, wrong `NEXT_PUBLIC_API_URL`, or the frontend address is missing from `CORS_ORIGINS` |
| Hindi PDF shows warning banner or boxes | Run `python scripts/download_fonts.py` |
| Backend crashes on a small server | Set `RAG_BACKEND=lexical` and skip `requirements-extras.txt` |
| Changed `NEXT_PUBLIC_API_URL` but nothing changes | Stop and restart `npm run dev` (it is read at build time) |
