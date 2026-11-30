-- Run this once in Supabase: Dashboard > SQL Editor > New query > paste > Run
create table if not exists public.reminders (
  id            uuid primary key default gen_random_uuid(),
  cnr           text not null,
  name          text not null,
  phone         text not null,
  language      text default 'English',
  case_title    text,
  court         text,
  next_hearing  date not null,
  sent_offsets  jsonb not null default '[]'::jsonb,
  active        boolean not null default true,
  created_at    timestamptz not null default now()
);
create index if not exists reminders_active_idx on public.reminders (active, next_hearing);

-- Personal data (phone numbers): block all public access. Only the backend, using the
-- service_role key, can read or write. Never put that key in the frontend.
alter table public.reminders enable row level security;
