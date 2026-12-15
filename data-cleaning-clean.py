#!/usr/bin/env python3
"""clean.py — tidy a messy customer sheet and print exactly what it fixed.

Input : messy.csv  (name, phone, email, city, product, amount, signup_date)
Output: clean.csv  + report.json

Standard library only. Every number in the report is counted, never estimated.
"""
import csv, json, re, sys
from datetime import datetime

PHONE_RE = re.compile(r"^(\+?20|0)?1[0125]\d{8}$")

def norm_phone(raw):
    s = re.sub(r"[^\d+]", "", raw or "")
    if s.startswith("+20"): s = "0" + s[3:]
    elif s.startswith("20") and len(s) == 12: s = "0" + s[2:]
    if not PHONE_RE.match(s): return None
    return "+20" + s[1:]

def norm_email(raw):
    s = (raw or "").strip().lower()
    s = re.sub(r"\s*\(\s*at\s*\)\s*|\s+at\s+", "@", s)
    s = s.replace(" ", "")
    return s if re.match(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", s) else None

def norm_date(raw):
    s = (raw or "").strip()
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try: return datetime.strptime(s, fmt).date().isoformat()
        except ValueError: pass
    return None

def looks_like_phone(v): return bool(re.fullmatch(r"[\d+\-\s]{8,}", (v or "").strip()))
def looks_like_name(v):  return bool(re.search(r"[^\d\s+\-]", v or ""))

def main(src="messy.csv", dst="clean.csv", rep="report.json"):
    with open(src, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    report = {"rows_in": len(rows), "swapped_fixed": 0, "name_cleaned": 0,
              "phone_fixed": 0, "phone_bad": 0, "email_fixed": 0, "email_bad": 0,
              "date_fixed": 0, "date_bad": 0, "city_cleaned": 0,
              "duplicates_removed": 0, "rows_out": 0}
    seen, out = set(), []

    for r in rows:
        rec = {k: (v or "").strip() for k, v in r.items()}

        if looks_like_phone(rec["name"]) and looks_like_name(rec["phone"]):
            rec["name"], rec["phone"] = rec["phone"], rec["name"]
            report["swapped_fixed"] += 1

        name = re.sub(r"\s+", " ", rec["name"]).strip()
        if name != r["name"]:
            report["name_cleaned"] += 1
        rec["name"] = name

        city = re.sub(r"\s+", " ", rec["city"]).strip()
        if city != r["city"]:
            report["city_cleaned"] += 1
        rec["city"] = city

        ph = norm_phone(rec["phone"])
        if ph:
            if ph != rec["phone"]: report["phone_fixed"] += 1
            rec["phone"] = ph
        else:
            report["phone_bad"] += 1
            continue

        em = norm_email(rec["email"])
        if em:
            if em != rec["email"]: report["email_fixed"] += 1
            rec["email"] = em
        else:
            report["email_bad"] += 1

        dt = norm_date(rec["signup_date"])
        if dt:
            if dt != rec["signup_date"]: report["date_fixed"] += 1
            rec["signup_date"] = dt
        else:
            report["date_bad"] += 1
            continue

        key = (rec["phone"], rec["product"], rec["signup_date"])
        if key in seen:
            report["duplicates_removed"] += 1
            continue
        seen.add(key)
        out.append(rec)

    out.sort(key=lambda x: (x["signup_date"], x["name"]))
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["name","phone","email","city","product","amount","signup_date"])
        w.writeheader(); w.writerows(out)
    report["rows_out"] = len(out)
    json.dump(report, open(rep, "w"), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main(*sys.argv[1:])
