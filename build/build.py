"""Builds index.html from template.html + content scraped from sobrave.org.au (WordPress REST API)."""
import json, html, math, re, sys
SITE = sys.argv[1]          # folder with scraped JSON
OUT = sys.argv[2]           # /home/user/sobrave
st = json.load(open(f'{SITE}/stories.json'))
vids = json.load(open(f'{SITE}/videos.json'))
prods = json.load(open(f'{SITE}/products.json'))

def clean(paras, drop=()):
    out = []
    for t, x in paras:
        if re.match(r'^\[.*\]$', x) or any(d in x for d in drop): continue
        out.append([t, x])
    return out
def mins(body): return max(1, math.ceil(sum(len(x.split()) for _, x in body) / 200))

def story(slug, **k):
    s = st[slug]; body = clean(s['paras'], k.pop('drop', ()))
    if 'keep' in k: body = body[k.pop('keep')]
    for i in k.pop('quote_idx', []): body[i][0] = 'q'
    for i in k.pop('head_idx', []): body[i][0] = 'h'
    d = dict(id=slug, title=s['title'], date=s['date'], link=s['link'], img=s['img'], body=body, read=mins(body))
    d.update(k); return d

S = []
# ---- personal stories (first = featured) ----
S.append(story('what-it-really-means-to-be-brave', kind='story', topic='Life after treatment', by='Rachelle Panitz, Founder',
  pull='Being brave isn’t about the absence of fear; it’s about taking action despite feeling scared.',
  ex='Ten years after her last Herceptin treatment, So Brave’s founder reflects on the quiet, everyday courage of the young women she has met.',
  quote_idx=[0]))
md = story('mothers-day-means-something-different-when-youve-faced-breast-cancer-young', kind='story', topic='Motherhood', by='Regina & Aleisha',
  ex='Two So Brave mums on the fear of recurrence, their little boys, and the strength you don’t know you have.',
  drop=('You can watch these stories',))
md['body'] = [['h', x] if x in ('Regina', 'Aleisha') else (['q', x] if x.startswith('“') else [t, x]) for t, x in md['body']]
S.append(md)
S.append(story('michelle-2019-ambassador', kind='story', topic='Diagnosis', by='Michelle, So Brave Model Ambassador',
  title='“I had no history of breast cancer in my family and yet it found me.”',
  ex='Told by her GP she was wasting her time on scans, Michelle insisted anyway. Mother of four, diagnosed at 39.', quote_idx=[0]))
S.append(story('amy-2019-ambassador', kind='story', topic='Diagnosis', by='Amy, So Brave Model Ambassador',
  title='“If I had known what I knew now I would have perhaps questioned further and asked for more tests.”',
  ex='29, a mum of three with no family history. Three years later, that same lump was stage 3 breast cancer.', drop=('give_form',)))
S.append(story('our-founder', kind='story', topic='Pregnancy & postpartum', by='So Brave', title='Rachelle’s story: how So Brave began',
  img='https://sobrave.org.au/wp-content/uploads/2025/11/050925_NatalieKoval_WeHumaniseHealth_0017.jpg',
  ex='Diagnosed at 32, six weeks after giving birth to her son. How one woman’s diagnosis became a national movement.', keep=slice(1, 10)))
S.append(story('the-fight-doesnt-end-after-treatment-why-mental-health-must-be-core-to-breast-cancer-care', kind='story', topic='Mental health',
  by='Rachelle Panitz, Founder', title='The fight doesn’t end after treatment',
  ex='Why mental health must be core to cancer care for young women, and why So Brave built bravespace.', drop=('HELP SO BRAVE',)))
# ---- news & advocacy ----
S.append(story('zoladex108', kind='news', topic='Medicines', by='So Brave', title='Zoladex 10.8mg: PBAC recommends broader listing',
  ex='The PBAC has recommended broadening the listing for the three-monthly Zoladex implant for ER-positive breast cancer in pre- and perimenopausal women.'))
S.append(story('triptorelin', kind='news', topic='Medicines', by='So Brave', title='Positive PBAC recommendation for ovarian suppression medicine',
  ex='An out-of-session PBAC meeting gave a positive recommendation for triptorelin 3.75mg, an ovarian suppressant.'))
S[-1]['body']=[['p',x] for _,x in S[-1]['body']]
S.append(story('so-brave-x-cancer-australia-partnership', kind='news', topic='Partnerships', by='So Brave', title='So Brave x Cancer Australia partnership',
  ex='Founder Rachelle Panitz and Cancer Australia CEO Prof Dorothy Keefe signed a National Partnership Agreement.'))
S.append(story('national-day-of-awareness', kind='news', topic='Case study', case=True, by='So Brave', title='The first National Day of Awareness',
  ex='On 1 September 2025, So Brave brought young women’s stories to Parliament House through Postcode to Parliament.', drop=('Explore stories and photos', 'Learn more on our')))
S.append(story('so-brave-australias-pioneering-charity-supporting-young-women-with-breast-cancer-is-proud-to-announce-it-has-been-awarded-1-million-in-funding-under-the-australian-governments-can',
  kind='news', topic='Case study', case=True, by='So Brave', title='$1 million for pregnancy and postpartum cancer care',
  ex='A Cancer Patient Support Program grant funds a first-of-its-kind national PAC Project, led by So Brave.', drop=('For further information', 'Carlos', '—ENDS—')))
S.append(story('resensation-mastectomies', kind='news', topic='Case study', case=True, by='So Brave', title='Bringing resensation mastectomies to Australia',
  ex='So Brave webinars in 2021 helped bring sensation-preserving reconstruction to Australian surgeons.', drop=('Watch the webinar', 'Resensation Mastectomy Webinar')))
S.append(story('blood-test-for-breast-cancer-detection', kind='news', topic='Case study', case=True, by='So Brave', title='A blood test for breast cancer detection',
  ex='So Brave supports research into blood tests that could make early detection easier for young women.', drop=('Watch our community', 'A Current Affair')))
S.append(story('advocacy-breakthrough-breast-cancer-drug-perjeta-recommended-to-be-listed-on-pbs-after-years-of-inequity', kind='news', topic='Medicines', by='So Brave',
  title='Perjeta recommended for the PBS after years of inequity', ex='A win for young women with HER2-positive early breast cancer, after years of community advocacy.'))

# dedupe safety, sort news newest first
personal = [s for s in S if s['kind'] == 'story']
news = sorted([s for s in S if s['kind'] == 'news'], key=lambda s: s['date'], reverse=True)
stories = personal + news

quotes = [
 dict(q='To all young mums faced with a breast cancer diagnosis, I just want to say: you’ve got this. Hang in there. Take one day at a time.', n='Regina', r='Mum of two boys'),
 dict(q='You don’t know how much strength you have inside you. It will come from nowhere when you least expect it.', n='Aleisha', r='Diagnosed when her son was 18 months old'),
 dict(q='The So Brave project was one of the most empowering days of my life.', n='Amy', r='So Brave Model Ambassador'),
 dict(q='I’m not a good mother without being a good me.', n='Michelle', r='So Brave Model Ambassador'),
 dict(q='Your fear is valid, but it does not define you.', n='Rachelle Panitz', r='Founder, diagnosed at 32'),
 dict(q='While you can pull the strength from within, you shouldn’t be doing it alone. And you don’t have to do it alone. We’re all here for you.', n='Aleisha', r='So Brave community'),
]
# verify every quote appears verbatim-ish in source text
src = json.dumps(st, ensure_ascii=False).lower().replace('’', "'")
for q in quotes:
    key = q['q'].lower().replace('’', "'")[:40].rstrip(' .:')
    key = key.replace('to all young mums faced with a breast cancer diagnosis: ', 'to all young mums faced with a breast cancer diagnosis')
    full=q['q'].lower().replace('’', "'").rstrip('.')
    if full not in src: print('WARN quote not verbatim:', q['q'])

videos = [dict(t=html.unescape(v['title']['rendered']), u=v['link']) for v in vids][:9]
products = [dict(n=html.unescape(p['name']).replace(' – Ladies', '').replace(' – Men’s', ''), p=int(p['prices']['price']) // 100, u=p['permalink'], img=p['images'][0]['src'] if p['images'] else '') for p in prods]
order = ['2027 So Brave Fundraiser Calendar', 'Legacy of Love', 'Letters of Love', 'I am SO BRAVE Tee']
products.sort(key=lambda p: next((i for i, o in enumerate(order) if p['n'].startswith(o)), 99))
products = products[:8]

data = dict(stories=stories, quotes=quotes, videos=videos, products=products)
tpl = open(f'{OUT}/template.html').read()
give = open(f'{SITE}/../img1.txt').read()
out = tpl.replace('{{DATA_JSON}}', json.dumps(data, ensure_ascii=False).replace('</', '<\\/')).replace('{{IMG_GIVE}}', give)
assert '{{' not in out, re.findall(r'\{\{[A-Z_]+\}\}', out)
open(f'{OUT}/index.html', 'w').write(out)
print('stories', len(personal), 'news', len(news), 'videos', len(videos), 'products', len(products), 'bytes', len(out))
for s in stories: print(' ', s['kind'], s['date'], s['read'], 'min', s['title'][:70], '| paras', len(s['body']))
