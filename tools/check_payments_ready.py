#!/usr/bin/env python3
"""Check the site meets a payment gateway's onboarding requirements.

Razorpay's own docs require these pages before it will issue live API
keys: About us, Contact us, Pricing details, Terms and conditions,
Privacy policy, Refunds/Cancellation policy. It runs automated checks
against the URLs you submit, so a page that exists but is unreachable
from the site, or a contact page with no phone number, fails the review
and costs days of back-and-forth.

This fails the build if any of that is missing, so the site cannot
drift out of compliance while nobody is looking.

Also enforces the house contact rule: the shared inbox is
hello@zeratech.io and the WhatsApp number is +91 98351 02324 on every
site in the portfolio, never a per-site address.

Usage: python3 tools/check_payments_ready.py
"""
import os
import re
import sys

REQUIRED = {
    'about.html':   ['about'],
    'contact.html': ['contact'],
    'pricing.html': ['pricing', 'price', 'fee'],
    'terms.html':   ['terms'],
    'privacy.html': ['privacy'],
    'refunds.html': ['refund', 'cancellation'],
}
EMAIL = 'hello@zeratech.io'
WA = '919835102324'
BAD_EMAIL = re.compile(r'hello@(?!zeratech\.io)[a-z0-9.-]+', re.I)

fails = []


def text_of(path):
    raw = open(path, encoding='utf-8').read()
    body = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', raw, flags=re.S)
    return raw, re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', body))


# 1. the six pages exist and are not empty stubs
for page, words in REQUIRED.items():
    if not os.path.exists(page):
        fails.append((page, 'REQUIRED PAGE MISSING', 'gateway review will fail'))
        continue
    raw, txt = text_of(page)
    if len(txt.split()) < 120:
        fails.append((page, 'too thin (%d words)' % len(txt.split()),
                      'gateways reject placeholder policy pages'))
    if not any(w in txt.lower() for w in words):
        fails.append((page, 'does not mention %s' % '/'.join(words), 'wrong content?'))

# 2. every required page is reachable from the home page footer
if os.path.exists('index.html'):
    home = open('index.html', encoding='utf-8').read()
    for page in REQUIRED:
        if page not in home:
            fails.append(('index.html', 'no link to %s' % page,
                          'gateway checks the pages are findable'))

# 3. contact page must carry a real email and a phone/WhatsApp
if os.path.exists('contact.html'):
    raw, txt = text_of('contact.html')
    if EMAIL not in raw:
        fails.append(('contact.html', 'missing %s' % EMAIL, 'house contact rule'))
    if WA not in raw:
        fails.append(('contact.html', 'missing WhatsApp %s' % WA,
                      'gateway wants a reachable phone number'))

# 4. pricing must show actual money, not "contact us for a quote"
if os.path.exists('pricing.html'):
    raw, txt = text_of('pricing.html')
    if not re.search(r'(₹|Rs\.?|INR)\s?[\d,]{3,}', txt):
        fails.append(('pricing.html', 'no actual price shown',
                      'gateways require stated pricing'))

# 5. refunds must commit to a timeline
if os.path.exists('refunds.html'):
    raw, txt = text_of('refunds.html')
    if not re.search(r'\d+\s*(working\s*)?days', txt, re.I):
        fails.append(('refunds.html', 'no refund timeline in days',
                      'a vague refund promise gets rejected'))

# 6. no per-site email anywhere
for root, _, files in os.walk('.'):
    if any(p in root for p in ('/.git', 'node_modules', '/tools', '/content')):
        continue
    for fn in files:
        if not fn.endswith('.html'):
            continue
        p = os.path.join(root, fn)
        hit = BAD_EMAIL.search(open(p, encoding='utf-8').read())
        if hit:
            fails.append((p.lstrip('./'), 'per-site email %s' % hit.group(0),
                          'house rule: use %s' % EMAIL))

if fails:
    print('%d PAYMENT-READINESS PROBLEM(S):' % len(fails))
    for f, what, why in fails:
        print('  %-34s %-34s %s' % (f[:34], what[:34], why))
    sys.exit(1)
print('payment gateway readiness: all six policy pages present, linked and specific')
