"""
Script 02: Synthetic Indian PII Data Generation
================================================
Generates realistic synthetic training data for Indian-specific PII types
that are not covered by public datasets:
  - Aadhaar numbers (12-digit, first digit 2–9)
  - PAN numbers     ([A-Z]{5}[0-9]{4}[A-Z])
  - Passport        (Indian series: [A-Z][0-9]{7})
  - Mobile          ([6-9][0-9]{9}, with +91 variants)
  - Indian names    (drawn from curated Indian name lists)
  - Indian cities   (curated list)

Also generates PERSON-heavy sentences using an Indian name corpus to
improve detection of South Asian names that en_core_web_sm often misses.

Run:
    python ml/scripts/02_generate_synthetic.py
"""

import json
import random
import re
import string
from pathlib import Path

SCRIPT_DIR = Path(__file__).parent
ML_DIR     = SCRIPT_DIR.parent
RAW_DIR    = ML_DIR / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

random.seed(42)

# ── Indian Name Corpus ─────────────────────────────────────────────────────────
FIRST_NAMES = [
    "Aarav", "Aditya", "Akash", "Amit", "Ananya", "Anjali", "Arjun",
    "Deepa", "Deepak", "Divya", "Gaurav", "Geeta", "Gopal", "Harish",
    "Kavya", "Kiran", "Krishnan", "Kumar", "Lakshmi", "Madhan",
    "Mahesh", "Manish", "Meena", "Mohan", "Nandini", "Naveen",
    "Neha", "Nikhil", "Nisha", "Pavan", "Pooja", "Pradeep",
    "Prakash", "Priya", "Rahul", "Raj", "Rajesh", "Raju",
    "Ramesh", "Ravi", "Rekha", "Rohit", "Sachin", "Sahana",
    "Sanjay", "Sankar", "Santhosh", "Sarita", "Seema", "Shiva",
    "Shreya", "Shweta", "Sneha", "Subramanian", "Suresh", "Swati",
    "Tanvi", "Uday", "Uma", "Varun", "Vijay", "Vikram", "Vinay",
    "Vishal", "Yamini", "Yogesh", "Zoya",
]
LAST_NAMES = [
    "Acharya", "Agarwal", "Bhat", "Bhattacharya", "Chandrasekhar",
    "Chaudhary", "Chowdhury", "Das", "Desai", "Dubey", "Garg",
    "Ghosh", "Goswami", "Gupta", "Iyer", "Jha", "Joshi",
    "Kaur", "Khan", "Krishnaswamy", "Kumar", "Malhotra",
    "Menon", "Mishra", "Mukherjee", "Nair", "Narayanan",
    "Panda", "Pandey", "Patel", "Pillai", "Rao", "Reddy",
    "Roy", "Sankaran", "Sarkar", "Sethi", "Shah", "Sharma",
    "Shukla", "Singh", "Sinha", "Srinivasan", "Trivedi",
    "Varma", "Venkatesh", "Verma", "Yadav",
]
CITIES = [
    "Ahmedabad", "Bengaluru", "Bhopal", "Chandigarh", "Chennai",
    "Coimbatore", "Delhi", "Ernakulam", "Gurgaon", "Hyderabad",
    "Indore", "Jaipur", "Kanpur", "Karur", "Kochi", "Kolkata",
    "Lucknow", "Madurai", "Mumbai", "Mysuru", "Nagpur",
    "Nashik", "Noida", "Patna", "Pune", "Ranchi",
    "Surat", "Thiruvananthapuram", "Vadodara", "Varanasi",
    "Visakhapatnam",
]
ORGS = [
    "Infosys", "Wipro", "TCS", "HCL Technologies", "Tech Mahindra",
    "Cognizant", "HDFC Bank", "ICICI Bank", "State Bank of India",
    "Reliance Industries", "Tata Motors", "Mahindra & Mahindra",
    "Sun Pharma", "Bajaj Auto", "Larsen & Toubro",
    "Indian Oil Corporation", "NTPC", "BHEL", "ONGC", "Coal India",
]


def rand_name():
    return f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"


# ── PII Generators ─────────────────────────────────────────────────────────────
def gen_aadhaar():
    first = random.randint(2, 9)
    rest  = [random.randint(0, 9) for _ in range(11)]
    digits = [first] + rest
    # Format as XXXX XXXX XXXX
    s = "".join(str(d) for d in digits)
    return f"{s[:4]} {s[4:8]} {s[8:]}"


def gen_pan():
    letters1 = "".join(random.choices(string.ascii_uppercase, k=5))
    digits   = "".join(random.choices(string.digits, k=4))
    letter2  = random.choice(string.ascii_uppercase)
    return f"{letters1}{digits}{letter2}"


def gen_passport():
    series = random.choice(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"))
    digits = "".join(random.choices(string.digits, k=7))
    return f"{series}{digits}"


def gen_mobile():
    first  = random.choice(["6", "7", "8", "9"])
    rest   = "".join(random.choices(string.digits, k=9))
    number = f"{first}{rest}"
    fmt = random.choice([
        number,
        f"+91{number}",
        f"+91 {number}",
        f"+91-{number}",
        f"0{number}",
        f"{number[:5]} {number[5:]}",
    ])
    return number, fmt


def gen_email(name: str):
    parts  = name.lower().split()
    domain = random.choice([
        "gmail.com", "yahoo.com", "outlook.com", "hotmail.com",
        "rediffmail.com", "icloud.com", "protonmail.com",
    ])
    separator = random.choice([".", "_", ""])
    return f"{parts[0]}{separator}{parts[-1]}@{domain}"


# ── Sentence Templates ─────────────────────────────────────────────────────────
def _find_span(text, substring):
    start = text.find(substring)
    if start == -1:
        return None
    return {"start": start, "end": start + len(substring),
            "label": None, "text": substring}


TEMPLATES_AADHAAR = [
    "My Aadhaar number is {aadhaar}.",
    "Aadhaar: {aadhaar} belongs to {name}.",
    "Please verify Aadhaar {aadhaar} for {name} from {city}.",
    "The UID number {aadhaar} was linked to the account.",
    "{name}'s Aadhaar card shows {aadhaar}.",
    "KYC document submitted — Aadhaar: {aadhaar}.",
    "Voter registration uses Aadhaar {aadhaar} of {name}.",
]

TEMPLATES_PAN = [
    "PAN number: {pan}.",
    "{name}'s PAN card is {pan}.",
    "Income tax filing for PAN {pan}.",
    "Verify PAN {pan} for {name} residing in {city}.",
    "The PAN {pan} was used for the transaction.",
    "Form 16 issued to {name} with PAN {pan}.",
]

TEMPLATES_PASSPORT = [
    "Passport number: {passport}.",
    "{name} holds Indian passport {passport}.",
    "Visa application for passport {passport}.",
    "Travel document: {passport} for {name} from {city}.",
    "Passport {passport} expires in 2029.",
]

TEMPLATES_MOBILE = [
    "Call me at {mobile}.",
    "{name}'s phone number is {mobile}.",
    "Contact: {mobile} for inquiries.",
    "OTP sent to {mobile}.",
    "Registered mobile: {mobile} for {name}.",
    "WhatsApp: {mobile}.",
    "Delivery to be confirmed at {mobile}.",
]

TEMPLATES_PERSON = [
    "{name} works at {org} in {city}.",
    "Please contact {name} for further details.",
    "{name} is the project lead based in {city}.",
    "Email {name} at {email}.",
    "The report was submitted by {name} from {org}.",
    "{name} from {city} has joined {org}.",
    "HR dept — {name} — employee ID 12345.",
]

TEMPLATES_MULTI = [
    "{name}'s Aadhaar is {aadhaar} and PAN is {pan}.",
    "Contact {name} at {mobile} or {email}.",
    "{name} (PAN: {pan}) is employed at {org}, {city}.",
    "Applicant: {name} | Mobile: {mobile} | Aadhaar: {aadhaar}",
    "{name} from {city} — passport {passport} — phone {mobile}.",
    "Email: {email} | PAN: {pan} | Aadhaar: {aadhaar}",
]


def _build_record(text: str, spans: list, source: str) -> dict:
    valid = [s for s in spans if s and s["label"]]
    if not valid:
        return None
    return {"text": text, "spans": valid, "source": source}


def generate_aadhaar_samples(n: int) -> list:
    records = []
    for tmpl in TEMPLATES_AADHAAR * (n // len(TEMPLATES_AADHAAR) + 1):
        if len(records) >= n:
            break
        name    = rand_name()
        aadhaar = gen_aadhaar()
        city    = random.choice(CITIES)
        text    = tmpl.format(aadhaar=aadhaar, name=name, city=city)
        spans   = []
        sp      = _find_span(text, aadhaar)
        if sp:
            sp["label"] = "AADHAAR"
            spans.append(sp)
        if name in text:
            ns = _find_span(text, name)
            if ns:
                ns["label"] = "PERSON"
                spans.append(ns)
        r = _build_record(text, spans, "synthetic_aadhaar")
        if r:
            records.append(r)
    return records[:n]


def generate_pan_samples(n: int) -> list:
    records = []
    for tmpl in TEMPLATES_PAN * (n // len(TEMPLATES_PAN) + 1):
        if len(records) >= n:
            break
        name = rand_name()
        pan  = gen_pan()
        city = random.choice(CITIES)
        text = tmpl.format(pan=pan, name=name, city=city)
        spans = []
        sp = _find_span(text, pan)
        if sp:
            sp["label"] = "PAN"
            spans.append(sp)
        if name in text:
            ns = _find_span(text, name)
            if ns:
                ns["label"] = "PERSON"
                spans.append(ns)
        r = _build_record(text, spans, "synthetic_pan")
        if r:
            records.append(r)
    return records[:n]


def generate_passport_samples(n: int) -> list:
    records = []
    for tmpl in TEMPLATES_PASSPORT * (n // len(TEMPLATES_PASSPORT) + 1):
        if len(records) >= n:
            break
        name     = rand_name()
        passport = gen_passport()
        city     = random.choice(CITIES)
        text     = tmpl.format(passport=passport, name=name, city=city)
        spans    = []
        sp = _find_span(text, passport)
        if sp:
            sp["label"] = "PASSPORT"
            spans.append(sp)
        if name in text:
            ns = _find_span(text, name)
            if ns:
                ns["label"] = "PERSON"
                spans.append(ns)
        r = _build_record(text, spans, "synthetic_passport")
        if r:
            records.append(r)
    return records[:n]


def generate_mobile_samples(n: int) -> list:
    records = []
    for tmpl in TEMPLATES_MOBILE * (n // len(TEMPLATES_MOBILE) + 1):
        if len(records) >= n:
            break
        name         = rand_name()
        raw, fmt_mob = gen_mobile()
        text         = tmpl.format(mobile=fmt_mob, name=name)
        spans        = []
        sp = _find_span(text, fmt_mob)
        if sp:
            sp["label"] = "PHONE_NUMBER"
            spans.append(sp)
        if name in text:
            ns = _find_span(text, name)
            if ns:
                ns["label"] = "PERSON"
                spans.append(ns)
        r = _build_record(text, spans, "synthetic_mobile")
        if r:
            records.append(r)
    return records[:n]


def generate_person_samples(n: int) -> list:
    records = []
    for tmpl in TEMPLATES_PERSON * (n // len(TEMPLATES_PERSON) + 1):
        if len(records) >= n:
            break
        name  = rand_name()
        org   = random.choice(ORGS)
        city  = random.choice(CITIES)
        email = gen_email(name)
        text  = tmpl.format(name=name, org=org, city=city, email=email)
        spans = []
        ns = _find_span(text, name)
        if ns:
            ns["label"] = "PERSON"
            spans.append(ns)
        if org in text:
            os_ = _find_span(text, org)
            if os_:
                os_["label"] = "ORGANIZATION"
                spans.append(os_)
        if city in text:
            cs = _find_span(text, city)
            if cs:
                cs["label"] = "LOCATION"
                spans.append(cs)
        if email in text:
            es = _find_span(text, email)
            if es:
                es["label"] = "EMAIL_ADDRESS"
                spans.append(es)
        r = _build_record(text, spans, "synthetic_person")
        if r:
            records.append(r)
    return records[:n]


def generate_multi_samples(n: int) -> list:
    records = []
    for tmpl in TEMPLATES_MULTI * (n // len(TEMPLATES_MULTI) + 1):
        if len(records) >= n:
            break
        name         = rand_name()
        aadhaar      = gen_aadhaar()
        pan          = gen_pan()
        passport     = gen_passport()
        _, fmt_mob   = gen_mobile()
        email        = gen_email(name)
        city         = random.choice(CITIES)
        org          = random.choice(ORGS)
        text = tmpl.format(
            name=name, aadhaar=aadhaar, pan=pan,
            passport=passport, mobile=fmt_mob,
            email=email, city=city, org=org
        )
        spans = []
        for val, label in [
            (name, "PERSON"), (aadhaar, "AADHAAR"), (pan, "PAN"),
            (passport, "PASSPORT"), (fmt_mob, "PHONE_NUMBER"),
            (email, "EMAIL_ADDRESS"), (city, "LOCATION"), (org, "ORGANIZATION"),
        ]:
            if val in text:
                s = _find_span(text, val)
                if s:
                    s["label"] = label
                    spans.append(s)
        r = _build_record(text, spans, "synthetic_multi")
        if r:
            records.append(r)
    return records[:n]


# ── Main ───────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("=" * 65)
    print("  PII Shield — Synthetic Data Generation")
    print("=" * 65)

    N_PER_TYPE = 3000  # samples per primary type
    N_MULTI    = 2000  # multi-entity sentences

    all_records = []
    generators  = [
        ("Aadhaar",   generate_aadhaar_samples,  N_PER_TYPE),
        ("PAN",       generate_pan_samples,       N_PER_TYPE),
        ("Passport",  generate_passport_samples,  N_PER_TYPE),
        ("Mobile",    generate_mobile_samples,    N_PER_TYPE),
        ("Person",    generate_person_samples,    N_PER_TYPE),
        ("Multi-PII", generate_multi_samples,     N_MULTI),
    ]

    for label, fn, n in generators:
        samples = fn(n)
        all_records.extend(samples)
        print(f"  ✅ {label:12s}: {len(samples):>5,} samples generated")

    # Shuffle
    random.shuffle(all_records)

    out = RAW_DIR / "synthetic_indian_pii.jsonl"
    with open(out, "w", encoding="utf-8") as f:
        for r in all_records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(f"\n  Total synthetic records : {len(all_records):,}")
    print(f"  Saved → {out}")
    print("=" * 65)

    # Print a few examples
    print("\n  Sample records:")
    for r in random.sample(all_records, min(3, len(all_records))):
        print(f"\n  TEXT  : {r['text']}")
        print(f"  SPANS : {r['spans']}")
