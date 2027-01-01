#!/usr/bin/env python3
"""
One-off: email the 2026 year-in-review teaser.

  python scripts/send_review_email.py --to someone@example.com   # test: that one address only
  python scripts/send_review_email.py --all                      # every subscriber

Requires RESEND_API_KEY. Reuses notify.py's subscriber list, sender and Resend endpoint.
"""
import argparse
import os
import sys

import requests

from notify import FROM_EMAIL, RESEND_API_URL, SITE_URL, get_subscribers

REVIEW_URL = f"{SITE_URL}/2026-review.html"
SUBJECT = "The JET Index 2026 in review: the year rates took the wheel"

BODY = f"""
<div style="font-family:-apple-system,Helvetica,Arial,sans-serif; max-width:480px; margin:0 auto; color:#16181c;">
  <h2 style="margin-bottom:4px; font-size:20px;">The year rates took the wheel</h2>
  <p style="font-size:13.5px; color:#71757d; margin-top:0;">JET Index &middot; 2026 in review. One letter a year, and this is it.</p>

  <p style="font-size:14.5px; line-height:1.6;">The S&amp;P 500 finished 2026 up 6.1%, which sounds quiet. It wasn't. The index fell in eight months and spent much of the autumn in correction territory. The bigger story was the price of money:</p>

  <ul style="font-size:14.5px; line-height:1.6; padding-left:20px;">
    <li>The JET composite never left the D&ndash;E band all year, but <b>its makeup changed completely</b>.</li>
    <li>The 10-year Treasury yield rose from 4.18% to 5.21%, so the <b>excess CAPE yield fell from 1.59% to 0.94%</b>.</li>
    <li>Two of the year's improvements came from <b>prices falling</b> (March and November), not from anything getting safer.</li>
    <li>We lengthened the tier-change confirmation to 14 days after testing a decade of daily data.</li>
  </ul>

  <p style="font-size:14.5px; line-height:1.6;">The full review walks through the year quarter by quarter, ties each move in the index to what was happening in the world, and closes with the three lines we're watching in 2027.</p>

  <p style="text-align:center; margin:22px 0;"><a href="{REVIEW_URL}" style="display:inline-block; background:#16181c; color:#fff; padding:12px 22px; border-radius:22px; text-decoration:none; font-weight:700; font-size:14px;">Read the 2026 year in review &rarr;</a></p>

  <p style="color:#71757d; font-size:11.5px; margin-top:28px; border-top:1px dashed #e7e2d8; padding-top:12px;">
    General information only, not investment advice. You're receiving this because you signed up for JET Index alerts at {SITE_URL}.
    Reply to this email if you'd like to stop receiving them.
  </p>
</div>
"""


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--to", help="send a test to this one address")
    g.add_argument("--all", action="store_true", help="send to every subscriber")
    args = ap.parse_args()

    key = os.environ.get("RESEND_API_KEY")
    if not key:
        print("RESEND_API_KEY missing; nothing sent.")
        sys.exit(1)

    recipients = [args.to] if args.to else get_subscribers()
    print(f"Sending to {len(recipients)} recipient(s)")
    failures = 0
    for email in recipients:
        r = requests.post(
            RESEND_API_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"from": FROM_EMAIL, "to": [email], "subject": SUBJECT, "html": BODY},
            timeout=30,
        )
        ok = r.status_code < 300
        failures += 0 if ok else 1
        print(("Sent " if ok else f"FAILED ({r.status_code}) ") + ("test address" if args.to else "subscriber"), "" if ok else r.text[:200])
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
