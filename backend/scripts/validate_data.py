"""Sanity-check the legal JSON files after you edit them:  python scripts/validate_data.py"""
import json
import sys
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "app" / "data"
errors = []
off = json.loads((D / "offences.json").read_text(encoding="utf-8"))
keys = {(e["law"], e["section"]) for e in off}
for e in off:
    for f in ("law", "section", "title", "life", "death", "bailable", "cognizable", "equivalent", "summary"):
        if f not in e:
            errors.append(f"offence {e.get('section')}: missing '{f}'")
    if not (e["life"] or e["death"]) and e.get("max_years") is None:
        errors.append(f"{e['law']} {e['section']}: needs max_years (or life/death = true)")
    other, num = e["equivalent"].split(" ", 1)
    if not any(k[0] == other and k[1].split("(")[0] == num.split("(")[0] for k in keys):
        errors.append(f"{e['law']} {e['section']}: equivalent {e['equivalent']} not found")
for name in ("rights", "provisions", "precedents", "legal_aid"):
    items = json.loads((D / f"{name}.json").read_text(encoding="utf-8"))
    ids = [i["id"] for i in items]
    if len(ids) != len(set(ids)):
        errors.append(f"{name}: duplicate ids")
print(f"{len(off)} offences checked")
print("\n".join(errors) or "All data files look valid.")
print("REMINDER: verify section numbers and punishments against the official bare acts before real use.")
sys.exit(1 if errors else 0)
