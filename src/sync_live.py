"""Pull products, articles and page copy from the live agrimprojects.com (WordPress/WooCommerce)
into data/content.json, and product / article / client images into img/ as WebP.

Run from agrim-home/:  python3 src/sync_live.py   then   python3 src/build.py
Downloads are cached in img/live-src/sync/ (gitignored), so re-runs only fetch new images.
"""
import json, os, re, html, urllib.request, concurrent.futures as cf
from html.parser import HTMLParser
from PIL import Image

LIVE = 'https://agrimprojects.com'
CACHE = 'img/live-src/sync/'
UA = {'User-Agent': 'curl/8.7.1', 'Accept': '*/*'}  # the site's firewall returns 406 to browser-like agents without browser headers


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()


def getjson(path):
    return json.loads(get(LIVE + path))


class Clean(HTMLParser):
    """Keep only text structure (headings, paragraphs, lists, tables, emphasis, links); drop builder markup."""
    KEEP = {'p', 'h2', 'h3', 'h4', 'ul', 'ol', 'li', 'strong', 'b', 'em', 'i', 'table', 'thead', 'tbody', 'tr', 'th', 'td', 'a', 'br', 'blockquote'}
    DROP = {'script', 'style', 'noscript', 'svg', 'figure', 'figcaption', 'form', 'button'}

    def __init__(self):
        super().__init__(convert_charrefs=True); self.out = []; self.skip = 0

    def handle_starttag(self, t, a):
        if t in self.DROP: self.skip += 1; return
        if self.skip: return
        if t == 'h1': t = 'h2'
        if t == 'h5' or t == 'h6': t = 'h4'
        if t not in self.KEEP: return
        if t == 'a':
            href = dict(a).get('href') or ''
            self.out.append(f'<a href="{html.escape(local_link(href))}">'); return
        self.out.append('<br>' if t == 'br' else f'<{t}>')

    def handle_endtag(self, t):
        if t in self.DROP: self.skip = max(0, self.skip - 1); return
        if self.skip: return
        if t == 'h1': t = 'h2'
        if t in ('h5', 'h6'): t = 'h4'
        if t in self.KEEP and t != 'br': self.out.append(f'</{t}>')

    def handle_data(self, d):
        if not self.skip: self.out.append(html.escape(d, quote=False))


def clean(h):
    c = Clean(); c.feed(h or ''); s = ''.join(c.out)
    s = s.replace('\xa0', ' ')
    s = re.sub(r'<(p|li|h2|h3|h4|strong|b|em|i)>\s*</\1>', '', s)  # empty wrappers
    s = re.sub(r'<(p|li|h2|h3|h4|strong|b|em|i)>\s*</\1>', '', s)
    s = re.sub(r'(<br>\s*){2,}', '<br>', s)
    return re.sub(r'\s+', ' ', s).strip()


def text(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h or ''))).strip()


def local_link(href):
    """Point links at the live site's products/articles to the matching page on this site."""
    m = re.match(r'https?://(?:www\.)?agrimprojects\.com/product/([^/?#]+)', href)
    if m: return f'products/{m.group(1)}.html'
    return href


CATS = {  # live category name -> (slug, title)
    'Welding': ('welding', 'Welding'), 'Power': ('power', 'Power'), 'Cold Cutting': ('cold-cutting', 'Cold Cutting'),
    'Cutting': ('cutting', 'Cutting'), 'PPE': ('ppe', 'PPE'), 'Valve': ('valve', 'Valve'), 'Valves': ('valve', 'Valve'),
    'Health & Environment': ('health-environment', 'Health & Environment'),
}
SERVICES = {'equipment-rental': 'rentals', 'steel-fabrication': 'fabrication',
            'manpower-supply-life-support': 'hr-life-support', 'maintenance-facility-management': 'facility-management'}


def page_text(slug):
    p = getjson(f'/wp-json/wp/v2/pages?slug={slug}')[0]['content']['rendered']
    return p


def main():
    os.makedirs(CACHE, exist_ok=True)
    for d in ('p', 'kb', 'clients'): os.makedirs('img/' + d, exist_ok=True)
    prods = getjson('/wp-json/wc/store/v1/products?per_page=100')
    posts = getjson('/wp-json/wp/v2/posts?per_page=100&_embed=wp:featuredmedia')
    jobs, data = {}, {'products': [], 'services': [], 'articles': [], 'clients': []}

    for p in prods:
        slug = p['slug']; names = [html.unescape(c['name']) for c in p['categories']]
        item = {'slug': slug, 'name': html.unescape(p['name']).strip(), 'short': clean(p['short_description']),
                'body': clean(p['description'])}
        if p['images']: jobs[('p', slug)] = p['images'][0]['src']; item['img'] = f'img/p/{slug}.webp'
        if slug in SERVICES:
            item['key'] = SERVICES[slug]; data['services'].append(item); continue
        cat = next((CATS[n] for n in names if n in CATS), None)
        if not cat: continue
        item['cat'] = cat[0]; data['products'].append(item)

    for s in posts:
        slug = s['slug']; fm = (s.get('_embedded', {}).get('wp:featuredmedia') or [{}])[0].get('source_url')
        art = {'slug': slug, 'title': text(s['title']['rendered']), 'date': s['date'][:10],
               'excerpt': text(s['excerpt']['rendered'])[:260], 'body': clean(s['content']['rendered'])}
        if fm: jobs[('kb', slug)] = fm; art['img'] = f'img/kb/{slug}.webp'
        data['articles'].append(art)

    for u in dict.fromkeys(re.findall(r'<img[^>]+src="([^"]+)"', page_text('our-clients'))):
        if 'background' in u: continue
        name = os.path.splitext(os.path.basename(u))[0].lower()
        jobs[('clients', name)] = u; data['clients'].append({'name': name, 'img': f'img/clients/{name}.webp'})

    def fetch(k):
        kind, slug = k; u = jobs[k]; raw = CACHE + f'{kind}-{slug}' + (os.path.splitext(u.split('?')[0])[1] or '.jpg')
        if not os.path.exists(raw): open(raw, 'wb').write(get(u))
        im = Image.open(raw); im.load()
        if im.mode in ('RGBA', 'LA', 'P'):
            im = im.convert('RGBA'); bg = Image.new('RGB', im.size, (255, 255, 255)); bg.paste(im, mask=im.split()[3]); im = bg
        im = im.convert('RGB'); im.thumbnail({'p': (1000, 1000), 'kb': (1400, 900), 'clients': (360, 180)}[kind])
        im.save(f'img/{kind}/{slug}.webp', quality=82, method=6)
        return k, im.size

    with cf.ThreadPoolExecutor(8) as ex:
        sizes = dict(ex.map(fetch, jobs))
    for coll, kind in (('products', 'p'), ('services', 'p'), ('articles', 'kb')):
        for it in data[coll]:
            if (kind, it['slug']) in sizes: it['w'], it['h'] = sizes[(kind, it['slug'])]
    data['products'].sort(key=lambda x: x['name'].lower())
    data['articles'].sort(key=lambda x: x['date'], reverse=True)
    os.makedirs('data', exist_ok=True)
    json.dump(data, open('data/content.json', 'w'), ensure_ascii=False, indent=1)
    print({k: len(v) for k, v in data.items()}, len(sizes), 'images')


if __name__ == '__main__':
    main()
