"""Generate a realistic dummy dataset of 5,000+ emails when Outlook is unavailable.

Usage:
    python -m scripts.generate_dummy_data
"""
from __future__ import annotations
import random
from datetime import datetime, timedelta

import pandas as pd
from faker import Faker

from .config import RAW_CSV, CATEGORY_KEYWORDS, BUSINESS_KEYWORDS
from .logger import get_logger

log = get_logger(__name__)
fake = Faker()
Faker.seed(42); random.seed(42)

SUBJECT_TEMPLATES = {
    "Job Related":     ["Job Opportunity at {co}", "Interview invitation - {role}", "Hiring for {role}", "Your resume - {role} position"],
    "Client Inquiry":  ["Inquiry about {prod}", "Request for quote - {prod}", "Pricing details {prod}", "Proposal needed for {prod}"],
    "Business Lead":   ["Partnership proposal with {co}", "Demo request for {prod}", "Collaboration opportunity", "New deal - {co}"],
    "Support Request": ["Issue with {prod}", "Need help: {prod} not working", "Support ticket #{tid}", "Bug report - {prod}"],
    "Spam":            ["You won a prize!", "Claim your free crypto", "Lottery winner notification", "Click here for free money"],
}

BODY_TEMPLATES = {
    "Job Related":     "Hi,\n\nWe came across your profile and would like to discuss a {role} opening at {co}. Please share your updated CV. Contact: {phone}.\n\nRegards,\n{name}",
    "Client Inquiry":  "Hello,\n\nWe are interested in {prod}. Please share pricing and a proposal. You can reach me at {phone} or {email2}.\n\nThanks,\n{name}",
    "Business Lead":   "Hi team,\n\nLet's schedule a demo for {prod} next week. We see strong synergy with {co}. Call me at {phone}.\n\nBest,\n{name}",
    "Support Request": "Hello support,\n\nWe are facing an issue with {prod}. The error appears during checkout. Ticket #{tid}. Phone: {phone}.\n\nRegards,\n{name}",
    "Spam":            "CONGRATULATIONS!!! You have been selected. Click here to claim your prize. Send your details to {email2}.",
}

PRODUCTS = ["AnalyticsPro", "CloudSync", "DataVault", "InsightHub", "MailerX", "QuickReport", "SmartCRM"]
ROLES    = ["Data Analyst", "Business Analyst", "Python Developer", "Automation Engineer", "Reporting Analyst"]
COMPANIES= [fake.company() for _ in range(50)]

def _row(i: int):
    cat = random.choices(
        list(CATEGORY_KEYWORDS.keys()),
        weights=[0.20, 0.25, 0.20, 0.25, 0.10],
    )[0]
    name  = fake.name()
    email = fake.email()
    co    = random.choice(COMPANIES)
    prod  = random.choice(PRODUCTS)
    role  = random.choice(ROLES)
    tid   = random.randint(1000, 9999)
    phone = fake.phone_number()
    email2= fake.email()

    subj  = random.choice(SUBJECT_TEMPLATES[cat]).format(co=co, role=role, prod=prod, tid=tid)
    body  = BODY_TEMPLATES[cat].format(role=role, co=co, prod=prod, tid=tid, phone=phone, email2=email2, name=name)
    date  = fake.date_time_between(start_date="-180d", end_date="now")
    has_att = random.random() < 0.25

    # sprinkle a business keyword
    if random.random() < 0.4:
        body += f"\n\nP.S. Regarding the {random.choice(BUSINESS_KEYWORDS)} as well."

    return {
        "id": i,
        "sender_name":  name,
        "sender_email": email,
        "subject":      subj,
        "date":         date.isoformat(),
        "body":         body,
        "has_attachment": has_att,
        "attachment_names": ";".join(fake.file_name() for _ in range(random.randint(1, 2))) if has_att else "",
        "_seed_category": cat,  # ground truth (only for evaluation)
    }

def generate(n: int = 5000) -> pd.DataFrame:
    log.info("Generating %d dummy emails...", n)
    df = pd.DataFrame([_row(i) for i in range(1, n + 1)])
    df.to_csv(RAW_CSV, index=False)
    log.info("Saved dummy dataset to %s", RAW_CSV)
    return df

if __name__ == "__main__":
    generate()
