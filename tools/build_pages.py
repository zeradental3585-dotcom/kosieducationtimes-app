#!/usr/bin/env python3
"""Generate the recruitment-side pages from one shell.

The site grew a second purpose in December 2026: placing English-medium
teachers with schools in the Kosi belt. That side needs pages the
student side never did - a pricing page, a refund policy, a service
page - and Razorpay's onboarding checks run automatically against
About, Contact, Pricing, Terms, Privacy and Refunds. Hand-writing six
heads means six chances to ship a wrong canonical or a stale og:url, so
they come from here instead.

Body content lives in content/*.html, one fragment per page, holding
only what goes inside <main>. Run this after editing a fragment.

Usage:  python3 tools/build_pages.py
"""
import os
import re
import json

BASE = 'https://www.kosieducationtimes.com/'
OUT = '.'
FRAGMENTS = 'content'

NAV = [
    ('Teachers', 'teach/index.html'),
    ('For Schools', 'for-schools.html'),
    ('Students', 'students.html'),
    ('About', 'about.html'),
    ('Contact', 'contact.html'),
]

PAGES = [
    # slug, title, description, lang, nav-current
    ('teach/index.html',
     "Teaching Jobs in Bihar's Kosi Belt: Honest Guide for North East Teachers",
     'What English medium schools in Saharsa, Madhepura and Supaul actually pay, '
     'how to check a school will pay you before you travel, how to spot a fake '
     'placement offer, and what living here is really like. Teachers pay us nothing.',
     'en', 'Teachers'),
    ('for-schools.html',
     'Hire English Medium Teachers in Saharsa, Madhepura, Supaul | KosiEducationTimes',
     'We find and screen English medium teachers for schools in the Kosi belt, '
     'including candidates from the North East. You pay only after a teacher '
     'joins and completes 30 days. Candidates are never charged.',
     'en', 'For Schools'),
    ('pricing.html',
     'Pricing: Teacher Placement Fees | KosiEducationTimes',
     'What we charge schools to place a teacher, stated in full: a one-time '
     'placement fee per successful hire, payable 30 days after joining. '
     'Teachers and candidates pay nothing, ever.',
     'en', 'For Schools'),
    ('refunds.html',
     'Cancellation and Refund Policy | KosiEducationTimes',
     'When a placement fee is refunded, when a free replacement applies, and '
     'how long a refund takes. Our 60-day replacement guarantee explained.',
     'en', None),
    ('students.html',
     'Students: Scholarships, Sarkari Naukri and Free Mock Tests | KosiEducationTimes',
     'Bihar scholarship deadlines, sarkari naukri guides for the Kosi division, '
     'and 380 free original mock test questions with explanations.',
     'hi', 'Students'),
]


def head(slug, title, desc, lang, ld_extra=None):
    # A directory index must canonicalise to the directory URL, not to
    # .../index.html, or the canonical and the sitemap disagree and Google
    # has to pick one.
    pretty = slug[:-len('index.html')] if slug.endswith('index.html') else slug
    url = BASE + ('' if pretty == '' else pretty)
    depth = slug.count('/')
    css = '../' * depth + 'css/style.css'
    ld = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "@id": url,
        "url": url,
        "name": re.sub(r'\s*\|.*$', '', title),
        "inLanguage": "hi-IN" if lang == 'hi' else "en-IN",
        "isPartOf": {"@type": "WebSite", "name": "KosiEducationTimes", "url": BASE},
        "publisher": {
            "@type": "Organization",
            "name": "KosiEducationTimes",
            "parentOrganization": {"@type": "Organization", "name": "Zera Technologies",
                                   "url": "https://zeratech.io/"}
        },
    }
    if ld_extra:
        ld.update(ld_extra)
    og = BASE + 'og-image.png'
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
<script async src="https://www.googletagmanager.com/gtag/js?id=G-P8ZC6376RC"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', 'G-P8ZC6376RC');
</script>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:locale" content="{'hi_IN' if lang == 'hi' else 'en_IN'}">
<meta property="og:image" content="{og}">
<meta property="og:image:secure_url" content="{og}">
<meta property="og:image:type" content="image/png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{og}">
<link rel="stylesheet" href="{css}">
<link rel="canonical" href="{url}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<script type="application/ld+json">
{json.dumps(ld, indent=2, ensure_ascii=False)}
</script>
</head>
<body>
'''


def header(slug, current):
    depth = slug.count('/')
    up = '../' * depth
    links = []
    for label, href in NAV:
        aria = ' aria-current="page"' if label == current else ''
        links.append(f'      <a href="{up}{href}"{aria}>{label}</a>')
    return ('<header class="site">\n  <div class="wrap">\n'
            f'    <a href="{up}index.html" class="logo">KosiEducation<span>Times</span></a>\n'
            '    <nav class="site">\n' + '\n'.join(links) +
            '\n    </nav>\n  </div>\n</header>\n\n')


def footer(slug):
    up = '../' * slug.count('/')
    return f'''
<footer class="site">
  <div class="wrap">
    <nav><a href="{up}about.html">About</a> &middot; <a href="{up}contact.html">Contact</a> &middot; <a href="{up}pricing.html">Pricing</a> &middot; <a href="{up}refunds.html">Refunds</a> &middot; <a href="{up}terms.html">Terms</a> &middot; <a href="{up}privacy.html">Privacy Policy</a></nav>
    <p>&copy; 2026 KosiEducationTimes, a property of <a href="https://zeratech.io/" target="_blank" rel="noopener noreferrer">Zera Technologies</a>. All rights reserved.</p>
    <p class="credit">Designed and developed by <a href="https://zeratech.io/" target="_blank" rel="noopener noreferrer">Zera Technologies</a></p>
  </div>
</footer>
</body>
</html>
'''


def build():
    made = []
    for slug, title, desc, lang, current in PAGES:
        frag = os.path.join(FRAGMENTS, slug.replace('/', '__') + '.frag')
        if not os.path.exists(frag):
            print('  MISSING FRAGMENT: %s' % frag)
            continue
        body = open(frag, encoding='utf-8').read()
        html = (head(slug, title, desc, lang) + header(slug, current)
                + '<main>\n  <div class="wrap">\n' + body
                + '\n  </div>\n</main>\n' + footer(slug))
        path = os.path.join(OUT, slug)
        os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
        open(path, 'w', encoding='utf-8').write(html)
        made.append(slug)
        print('  built %s' % slug)
    return made


if __name__ == '__main__':
    print('building recruitment pages:')
    n = build()
    print('%d page(s) written' % len(n))
