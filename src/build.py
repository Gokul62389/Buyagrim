"""Build the Agrim site: shared header/nav/footer + every inner page, from data/content.json and the data below.

Run from agrim-home/:  python3 src/build.py
Writes HTML into the site root (index.html, about.html, products/…, knowledge/…) for GitHub Pages.
"""
import json, os, re, html, hashlib, glob
from urllib.parse import quote
from datetime import date

E = lambda s: html.escape(str(s), quote=True)
DATA = json.load(open('data/content.json'))
VER = {f: hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] for f in ('site.css', 'site.js')}
TEL_OFFICE, TEL_STORE, MAIL = '+96566976206', '+96565569002', 'sales@agrimprojects.com'
WA = '96566976206'  # live site lists no WhatsApp number; the office line is a mobile
SOCIAL = {'Facebook': 'https://www.facebook.com/profile.php?id=61577733704620',
          'Instagram': 'https://www.instagram.com/agrimprojects/',
          'LinkedIn': 'https://www.linkedin.com/company/agrim-projects-services'}

# ---------------------------------------------------------------- site data not in WordPress' API
CATS = [  # slug, title, card line, intro, image for the page header
    ('welding', 'Welding', 'Where metal meets mastery: welding solutions with unmatched precision, strength and endurance.',
     'Ador welding machines and consumables and APS Waco accessories, stocked in Kuwait for fabrication shops, shutdowns and pipelines.', 'img/prod-welding.webp'),
    ('power', 'Power', 'From critical operations to everyday needs. Built tough, built to last.',
     'Mahindra Powerol and Energon diesel generators from 5 kVA to 3000 kVA, for prime and standby power on sites and in plants.', 'img/prod-power.webp'),
    ('cold-cutting', 'Cold Cutting', 'Cut with precision, without the heat.',
     'E.H. Wachs pipe cutting, beveling and flange facing machines for safe, spark-free work in hazardous areas.', 'img/prod-cutting.webp'),
    ('cutting', 'Cutting', 'Clean cuts and fast grinding, from disc to CNC.',
     'Saint-Gobain Flexovit and Perflex cutting and grinding wheels, and CNC plasma cutting machines.', None),
    ('lifting', 'Lifting', 'Lifting equipment for site and workshop.', 'Our lifting range is being added to the website. Tell us what you need and our team will advise.', None),
    ('ppe', 'PPE', '100% cotton coveralls that breathe.', 'French Terrain cotton coveralls and uniforms, including fire-rated coveralls, made for Gulf heat.', 'img/prod-ppe.webp'),
    ('valve', 'Valve', 'Valves approved for Kuwait’s oil sector.', 'Shalimar valves, approved by KOC, and the RS-2 valve exerciser for keeping critical valves operable.', None),
    ('health-environment', 'Health & Environment', 'Cleaner water, less waste, safer air.',
     'BioKube sewage treatment plants, Solwearth organic waste converters and Shycocan virus attenuation devices.', None),
]
CAT = {c[0]: c for c in CATS}
SERVICES = [  # key, title, image, card line (also used on the home page)
    ('rentals', 'Equipment Rentals', 'img/svc-rental.webp', 'Power generators, tower lights, diesel welding generators, welding machines, Trav L, split frame and guillotine cutters, on flexible rental terms.'),
    ('fabrication', 'Fabrication', 'img/svc-fabrication.webp', 'Precision steel and aluminium fabrication, structural and pipeline, from our workshops in Mina Abdullah and Al Rai. Local agent for Ador Projects.'),
    ('hr-life-support', 'HR & Life Support', 'img/svc-hr.webp', 'Skilled manpower recruited from India, Thailand, the Philippines and Nepal, with accommodation, food, transport, medical, payroll and compliance.'),
    ('facility-management', 'Maintenance & Facility Management', 'img/svc-facility.webp', 'Routine maintenance, preventive care and full facility services for commercial, industrial and institutional sites.'),
]
SVC_BODY = {s['key']: s for s in DATA['services']}
ASSOCIATES = [  # from the live International Associates page
    ('Ador Welding Limited', 'ador', 'Established in 1951, Ador (formerly Advani-Oerlikon) is one of the leading welding companies in India, manufacturing welding equipment, consumables and welding automation solutions, with a Flares & Process Equipment division for more than 30 years.'),
    ('APS Waco', 'aps-waco', 'A subsidiary of Agrim Projects specialising in welding accessories: electrode holders, earth clamps, cable connectors, chipping hammers and gas trolleys, built to exceed industrial standards. Most items are contract-manufactured by Welspring.'),
    ('Stanvac International', 'stanvac', 'Stanvac International makes welding consumables, stainless steel and nickel-alloy wires, brazing alloys and industrial maintenance solutions for distributors and manufacturers worldwide.'),
    ('Tri Tool Technologies', 'tritool', 'Tri Tool Technologies (USA) builds portable machine tools for cutting, severing and beveling pipe and tube, to the highest industry standards.'),
    ('E.H. Wachs', 'wachs', 'Part of the ITW group, E.H. Wachs (USA) is one of the world’s best manufacturers in welding and cutting, specialising in pipe cutting and beveling products.'),
    ('French Terrain', 'french-terrain', 'A leading Indian uniform brand making high-quality 100% cotton coveralls and uniforms, including fire-rated coveralls.'),
    ('Mahindra & Mahindra', 'powerol', 'One of India’s largest manufacturing groups, with 100+ companies. Powerol is Mahindra’s generator manufacturing division.'),
    ('Saint-Gobain', 'saint-gobain', 'One of the largest manufacturers across many segments, making abrasives under the Perflex and Flexovit names in plants around the world.'),
    ('Shalimar Valves', 'shalimar', 'A leading Indian manufacturer of valves, approved by KOC.'),
    ('Shilchar', 'shilchar', 'Shilchar Technologies (India) is a leading manufacturer of transformers, exporting to many countries.'),
    ('Shycocan', 'shycocan', 'A virus attenuation device that protects indoor spaces from viruses including Covid-19, tested and approved by health ministries and laboratories worldwide.'),
    ('Solwearth', 'solwearth', 'Solwearth Ecotech builds organic waste converters for restaurants up to small townships, with a focus on sustainable development.'),
    ('BioKube', 'biokube', 'A Danish maker of compact biological sewage treatment plants for decentralised wastewater, producing water clean enough for reuse or safe discharge.'),
    ('Energon Generators', 'energon', 'A Turkish manufacturer of diesel and natural-gas generator sets for industrial backup and continuous commercial power, built to international standards.'),
    ('Luxtower', 'luxtower', 'Mobile lighting towers for construction, mining, roadworks and events: powerful wide-area light, fuel efficient and quick to deploy.'),
]
GROUP = [
    ('Abron GTC Company', 'Sewage treatment plants, effluent treatment plants and environment protection products.'),
    ('Al Hudebiya International GTC Company', 'General trading and contracting, specialised in mechanical and electrical contracts.'),
    ('Apex Aluminum', 'Aluminium fabrication and metal fabrication.'),
    ('Delite Engineering', 'Interior and exterior decoration, and advertising and promotional material manufacturing.'),
    ('Financial Structure Solutions Holding Company', 'Financial advisory and investment consultancy.'),
    ('Food Center', 'Foodstuff and supermarket supplies.'),
    ('Haya Airport Restaurant', 'Airport restaurant and catering services.'),
    ('Link Center', 'Customised carpentry products.'),
    ('Q8 Chemicals', 'Coating materials, hot and cold rubber linings, and drilling chemicals.'),
    ('Steel United', 'Custom fabrication and machine shop.'),
]
CLIENTS = [  # (file in img/clients/, name, width, height): the client-supplied logo set plus the live site's extras
    ('koc', 'Kuwait Oil Company', 160, 154),
    ('knpc', 'KNPC', 181, 177),
    ('abj', 'ABJ Engineering & Contracting', 236, 70),
    ('acme', 'ACME', 248, 220),
    ('afcons', 'Afcons', 161, 50),
    ('al-dhow', 'Al Dhow', 200, 137),
    ('al-magwa', 'Al Magwa Engineering & Contracting', 228, 88),
    ('al-mulla', 'Al Mulla Group', 129, 123),
    ('al-muntasser', 'Al Muntasser Contracting & Trading', 200, 70),
    ('al-khaddah', 'Al-Khaddah', 182, 80),
    ('al-yousifi', 'Al-Yousifi Engineering & Construction', 140, 90),
    ('alghanim', 'Alghanim Industries', 221, 59),
    ('almeer', 'Almeer', 209, 154),
    ('almen', 'Almen', 187, 188),
    ('apex-energy', 'Apex Energy', 316, 67),
    ('arabi-enertech', 'Arabi Enertech', 312, 75),
    ('borets', 'Borets', 259, 195),
    ('burgan-drilling', 'Burgan Drilling', 246, 159),
    ('canar', 'Canar', 145, 76),
    ('cggc', 'China Gezhouba Group (CGGC)', 223, 169),
    ('clic', 'CLIC', 100, 91),
    ('combined-group', 'Combined Group Contracting', 136, 90),
    ('darren-united', 'Darren United', 440, 111),
    ('dodsal', 'Dodsal', 300, 99),
    ('essar', 'Essar', 301, 101),
    ('g4s', 'G4S', 82, 48),
    ('gulf-cable', 'Gulf Cables & Electrical Industries', 221, 78),
    ('gulf-spic', 'Gulf Spic General Trading & Contracting', 406, 120),
    ('heisco', 'HEISCO', 96, 62),
    ('hot', 'HOT Engineering & Construction', 315, 160),
    ('house-of-development', 'House of Development', 233, 98),
    ('hss', 'HSS', 105, 86),
    ('hyundai', 'Hyundai Engineering & Construction', 121, 28),
    ('isco', 'ISCO', 171, 86),
    ('kharafi', 'Khalid Ali Al Kharafi', 128, 180),
    ('khalil-bahman', 'Khalil Bahman', 180, 201),
    ('kirby', 'Kirby Building Systems', 189, 60),
    ('kmc', 'KMC', 100, 97),
    ('kuwait-cement', 'Kuwait Cement Company', 150, 49),
    ('krh', 'Kuwait Resources House', 304, 162),
    ('mark', 'Mark Technologies', 200, 112),
    ('mecc', 'Mechanical Engineering & Contracting (MECC)', 283, 71),
    ('nbtc', 'NBTC', 223, 79),
    ('nesr', 'NESR', 254, 199),
    ('novomet', 'Novomet', 292, 132),
    ('recafco', 'RECAFCO', 193, 113),
    ('rizzani', 'Rizzani de Eccher', 150, 44),
    ('robt', 'Rizzani de Eccher, OHL, BC and Trevi', 198, 79),
    ('sbc', 'SBC', 135, 132),
    ('sepcoiii', 'SEPCOIII', 190, 51),
    ('shaastec', 'Shaastec International', 392, 116),
    ('shbc', 'SHBC', 144, 144),
    ('sigs', 'Smith International Gulf Services', 430, 84),
    ('spetco', 'SPETCO', 270, 187),
    ('sweety-national', 'Sweety National', 440, 93),
    ('touristic-enterprise', 'Touristic Enterprises Company', 150, 30),
    ('xcite', 'Xcite', 150, 48),
    ('xpo', 'XPO', 107, 91),
]
TESTIMONIALS = [
    ('Mr. Khaled Al-Mansoori', 'Senior Operations Manager', 'Working with Agrim Projects Services has been a game-changer for our operations. Their expertise in fabrication, equipment rentals, and facility management is unmatched, and their team consistently delivers reliable and efficient solutions.'),
    ('Juby', 'Sales Engineer, Diplomacy GTC Co', 'AGRIM provides better service and business excellence.'),
    ('Abdul Basit', 'Sales Engineer, Kuwait Oiler', 'Quick responses.'),
]
GALLERY = [  # src, caption, filter
    ('img/banner-2.webp', 'Structural steel fabricated in our workshop', 'Fabrication'),
    ('img/svc-fabrication.webp', 'Heavy fabrication bay, Mina Abdullah', 'Fabrication'),
    ('img/banner-3.webp', 'Cold cutting machine on a pipe', 'Equipment'),
    ('img/banner-1.webp', 'Mahindra Powerol generator and Ador welding machines', 'Equipment'),
    ('img/svc-rental.webp', 'Rental fleet ready for dispatch', 'Rentals'),
    ('img/svc-facility.webp', 'Facility management on site', 'Services'),
    ('img/svc-hr.webp', 'Manpower and life support teams', 'Services'),
]

LIVE_PAGES = {'': 'index.html', 'about-us': 'about.html', 'contact-us': 'contact.html', 'services': 'services.html', 'international-associates': 'associates.html',
              'group-companies': 'group-companies.html', 'our-clients': 'clients.html', 'customer-feedback': 'testimonials.html', 'gallery-2': 'gallery.html', 'blog': 'knowledge.html',
              'welding': 'business/welding.html', 'power': 'business/power.html', 'cold-cutting': 'business/cold-cutting.html', 'cutting-2': 'business/cutting.html',
              'ppe-2': 'business/ppe.html', 'valve': 'business/valve.html', 'lifting': 'business/lifting.html', 'health-environment': 'business/health-environment.html', 'shop': 'products.html'}
NAV = [('index.html', 'Home'), ('about.html', 'About Us'), ('services.html', 'Services'), ('BUSINESS', 'Business'),
       ('associates.html', 'International Associates'), ('group-companies.html', 'Group Companies'), ('clients.html', 'Our Clients'),
       ('testimonials.html', 'Testimonials'), ('gallery.html', 'Gallery'), ('knowledge.html', 'Knowledge Center')]

COMPANY = ('associates.html', 'group-companies.html', 'clients.html', 'testimonials.html', 'gallery.html')

# ---------------------------------------------------------------- shared pieces
MARK = '<img class="mark" src="{R}img/logo-mark.png?v=2" alt="" width="174" height="192">'
BRAND = '<a class="brand" href="{R}index.html" aria-label="Agrim Projects Services, home">' + MARK + '<span class="word"><b>AGRIM</b><small>PROJECTS SERVICES</small></span></a>'
ICON = {
    'Facebook': '<path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4c-.3 0-1.2-.1-2.3-.1-2.3 0-3.8 1.4-3.8 3.9v2.3H7.9v3h2.6V21z"/>',
    'Instagram': '<path fill-rule="evenodd" d="M7.8 3h8.4A4.8 4.8 0 0 1 21 7.8v8.4a4.8 4.8 0 0 1-4.8 4.8H7.8A4.8 4.8 0 0 1 3 16.2V7.8A4.8 4.8 0 0 1 7.8 3m0 1.8a3 3 0 0 0-3 3v8.4a3 3 0 0 0 3 3h8.4a3 3 0 0 0 3-3V7.8a3 3 0 0 0-3-3zM12 7.6a4.4 4.4 0 1 1 0 8.8 4.4 4.4 0 0 1 0-8.8m0 1.8a2.6 2.6 0 1 0 0 5.2 2.6 2.6 0 0 0 0-5.2m4.7-3.2a1.1 1.1 0 1 1 0 2.2 1.1 1.1 0 0 1 0-2.2"/>',
    'LinkedIn': '<path d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5M3 9.5h4V21H3zm7 0h3.8v1.6h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.6 4.8 6V21h-4v-5.2c0-1.2 0-2.8-1.7-2.8s-2 1.3-2 2.7V21h-4z"/>',
    'Map': '<path d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7m0 9.5A2.5 2.5 0 1 1 12 6.5a2.5 2.5 0 0 1 0 5"/>',
    'WhatsApp': '<path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2Zm5.3 14.1c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.6-4-4.7-4.2-.1-.2-1.1-1.5-1.1-2.8s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.3 0 .5l-.4.6-.4.4c-.1.1-.3.3-.1.6.2.3.7 1.2 1.6 2 1.1 1 2 1.3 2.3 1.4.3.1.5.1.6-.1l.8-1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.1 1.2Z"/>',
}
svg = lambda k: f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[k]}</svg>'
MAP_OFFICE = 'https://www.google.com/maps/search/?api=1&amp;query=Al+Habdan+Tower+Mangaf+Kuwait'
MAP_STORE = 'https://www.google.com/maps/search/?api=1&amp;query=Yard+119+MRC+Mina+Abdullah+Kuwait'
CAT_COUNT = {c[0]: sum(p['cat'] == c[0] for p in DATA['products']) for c in CATS}


def head(R, title, desc):
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="icon" href="{R}img/logo-mark.png?v=2">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;600;700;800&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;600&display=swap">
<link rel="stylesheet" href="{R}site.css?v={VER['site.css']}">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>

<div class="topbar">
  <p>Mangaf, Kuwait <i>·</i> <a href="mailto:{MAIL}">{MAIL}</a> <i>·</i> Sat – Thu: 8.00am to 4.30pm</p>
  <p class="call">Call anytime <a href="tel:{TEL_OFFICE}">+965 66976206</a></p>
</div>
'''


def nav(R, cur):
    biz = ''.join(f'<a href="{R}business/{c[0]}.html">{E(c[1])}</a>' for c in CATS) + f'<a class="dd-all" href="{R}products.html">All products →</a>'
    # the 5 company pages share one dropdown so the bar fits on 1025px+ laptops; the drawer and footer list them flat
    group = [(h, l) for h, l in NAV if h in COMPANY]
    out = []
    for href, label in NAV:
        if href in COMPANY:
            if href != group[0][0]: continue
            on = ' aria-current="page"' if cur in COMPANY else ''
            items = ''.join(f'<a href="{R}{h}"' + (' aria-current="page"' if cur == h else '') + f'>{l}</a>' for h, l in group)
            out.append(f'<div class="dd"><button type="button" aria-expanded="false" aria-controls="dd-co"{on}>Company <span aria-hidden="true">▾</span></button><div class="dd-menu" id="dd-co">{items}</div></div>')
        elif href == 'BUSINESS':
            on = ' aria-current="page"' if cur in ('business', 'products') else ''
            out.append(f'<div class="dd"><button type="button" aria-expanded="false" aria-controls="dd-biz"{on}>Business <span aria-hidden="true">▾</span></button><div class="dd-menu" id="dd-biz">{biz}</div></div>')
        else:
            on = ' aria-current="page"' if cur == href else ''
            out.append(f'<a href="{R}{href}"{on}>{label}</a>')
    return f'''<header class="nav" id="nav">
      {BRAND.format(R=R)}
      <nav class="links" aria-label="Main">{''.join(out)}</nav>
      <a class="nav-cta" href="{R}contact.html">Contact us</a>
      <button class="burger" type="button" aria-expanded="false" aria-controls="drawer" aria-label="Open menu"><span></span><span></span></button>
    </header>'''


def drawer(R, cur):
    items = []
    for href, label in NAV:
        if href == 'BUSINESS':
            items.append('<details><summary>Business</summary>' + ''.join(f'<a href="{R}business/{c[0]}.html">{E(c[1])}</a>' for c in CATS) + f'<a href="{R}products.html">All products</a></details>')
        else:
            items.append(f'<a href="{R}{href}"' + (' aria-current="page"' if cur == href else '') + f'>{label}</a>')
    return f'''<div class="drawer" id="drawer" role="dialog" aria-modal="true" aria-label="Menu" hidden>
  <div class="dr-top">{BRAND.format(R=R)}<button class="dr-close" type="button" aria-label="Close menu">✕</button></div>
  <nav aria-label="Mobile">{''.join(items)}</nav>
  <a class="btn btn-r" href="{R}contact.html">Contact us<span class="ar">→</span></a>
</div>'''


def footer(R):
    comp = ''.join(f'<a href="{R}{h}">{l}</a>' for h, l in NAV[1:] if h != 'BUSINESS') + f'<a href="{R}contact.html">Contact Us</a>'
    biz = ''.join(f'<a href="{R}business/{c[0]}.html">{E(c[1])}</a>' for c in CATS)
    soc = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{k}</a>' for k, u in SOCIAL.items())
    return f'''<footer class="foot">
  <div class="ft-cols">
    <div class="ft-brand">
      {BRAND.format(R=R)}
      <p>Established in 2008. Products, services and engineering solutions for oil &amp; gas, defense, power and other major industries across Kuwait.</p>
      <span class="chip">ISO 9001:2015</span>
    </div>
    <nav aria-label="Company"><h3>COMPANY</h3>{comp}</nav>
    <nav aria-label="Business"><h3>BUSINESS</h3>{biz}</nav>
    <div class="ft-contact"><h3>CONTACT</h3><p>Office: A12, Al Habdan Tower,<br>Mangaf 53704</p><p>Store: Yard 119, MRC,<br>Mina Abdullah</p><a href="tel:{TEL_OFFICE}">+965 66976206 (Office)</a><a href="tel:{TEL_STORE}">+965 65569002 (Store)</a><a href="mailto:{MAIL}">{MAIL}</a><p>Sat – Thu: 8.00am to 4.30pm</p></div>
  </div>
  <div class="ft-legal"><p>© {date.today().year} Agrim Projects Services · ISO 9001:2015</p><p>{soc}</p></div>
</footer>

<script src="{R}site.js?v={VER['site.js']}" defer></script>
</body>
</html>
'''


def page_hero(R, cur, title, lead='', crumbs=(), img=None, cls='', slim=False):
    cr = ''.join(f'<a href="{R}{h}">{E(l)}</a><span aria-hidden="true">/</span>' for h, l in crumbs)
    bg = f'<div class="ph-bg"><img src="{R}{img}" alt="" fetchpriority="high"></div>' if img else ''
    return f'''<main id="main">
<section class="hero hero-in{(' ' + cls) if cls else ''}">
  <div class="hero-card ph-card">
    {bg}
    {nav(R, cur)}
    <div class="ph-copy">
      <nav class="crumbs" aria-label="Breadcrumb"><a href="{R}index.html">Home</a><span aria-hidden="true">/</span>{cr}<span aria-current="page">{E(title)}</span></nav>
      {'' if slim else f'<h1 class="h-page">{E(title)}</h1>'}
      {f'<p class="lead">{lead}</p>' if lead else ''}
    </div>
  </div>
</section>
{drawer(R, cur)}
'''


def cta(R, title='Have a project in mind?', text='Tell us what you need: equipment, rental, fabrication or manpower. Our team replies within one working day.'):
    return f'''<section class="sec cta-band"><div class="cta-in">
  <div><h2 class="h-m">{E(title)}</h2><p>{E(text)}</p></div>
  <div class="acts"><a class="btn btn-w" href="{R}contact.html">Contact us<span class="ar ar-r">→</span></a><a class="btn btn-ghost" href="https://wa.me/{WA}" target="_blank" rel="noopener">{svg('WhatsApp')}WhatsApp</a></div>
</div></section>'''


def write(path, content):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    open(path, 'w').write(content)


def tidy(body, name=None):
    """Live descriptions bold whole paragraphs and headings; let the page typography do that."""
    body = re.sub(r'<(h[234])>\s*<(?:b|strong)>(.*?)</(?:b|strong)>\s*</\1>', r'<\1>\2</\1>', body)
    body = re.sub(r'<p>\s*<(?:b|strong)>((?:(?!</?(?:b|strong)>).)*)</(?:b|strong)>\s*</p>', r'<p>\1</p>', body)
    if name:
        m = re.match(r'\s*<(h[234])>(.*?)</\1>', body)
        if m and re.sub('<[^>]+>', '', m.group(2)).lower().startswith(name.lower()[:12]): body = body[m.end():]
    arts = {x['slug'] for x in DATA['articles']}
    def loc(m):
        path = m.group(1).strip('/')
        if path in LIVE_PAGES: return f'<a href="{LIVE_PAGES[path]}">'
        if path in arts: return f'<a href="knowledge/{path}.html">'
        if path.startswith('product/'): return f'<a href="products/{path[8:]}.html">'
        return m.group(0)
    body = re.sub(r'<a href="https?://(?:www\.)?agrimprojects\.com/?([^"#?]*)">', loc, body)
    for live, key in (('equipment-rental', 'rentals'), ('steel-fabrication', 'fabrication'),
                      ('manpower-supply-life-support', 'hr-life-support'), ('maintenance-facility-management', 'facility-management')):
        body = body.replace(f'<a href="products/{live}.html">', f'<a href="services/{key}.html">')
    body = re.sub(r'<a href="(?!https?:|mailto:|tel:|#|\.\./)([^"]+)">', r'<a href="../\1">', body)  # pages that use it live one level down
    return body


def pcard(R, p, h='h3'):
    c = CAT[p['cat']][1]
    img = f'<img src="{R}{p["img"]}" alt="" width="{p.get("w", 600)}" height="{p.get("h", 600)}" loading="lazy">' if p.get('img') else ''
    return (f'<a class="p-card" href="{R}products/{p["slug"]}.html" data-cat="{p["cat"]}" data-q="{E((p["name"] + " " + c).lower())}">'
            f'<span class="p-ph">{img}</span><span class="p-meta"><small>{E(c)}</small><{h}>{E(p["name"])}</{h}></span><span class="ar ar-r" aria-hidden="true">→</span></a>')


# ---------------------------------------------------------------- pages
def build_index():
    src = open('src/pages/index.html').read()
    R = ''
    out = (src.replace('{{HEAD}}', head(R, 'Agrim Projects Services · Kuwait', 'Kuwait’s stockist and supplier of welding, cutting and power equipment since 2008, plus rentals, fabrication, HR & life support and facility management.'))
              .replace('{{NAV}}', nav(R, 'index.html')).replace('{{DRAWER}}', drawer(R, 'index.html')).replace('{{FOOTER}}', footer(R)))
    write('index.html', out)


def build_about():
    R = ''
    areas = [('Material Supply', 'Welding, power, cutting, PPE, valves and environmental products from the world’s best manufacturers, stocked in Kuwait.'),
             ('Construction & Maintenance', 'Steel and aluminium fabrication, facility construction and planned maintenance.'),
             ('Logistical & Support Services', 'Life support for project teams: accommodation, food, transport and medical.'),
             ('Labour Brokerage & Rentals', 'Skilled manpower supply and equipment rental on flexible terms.')]
    body = f'''{page_hero(R, 'about.html', 'About Agrim', 'Products, services and engineering solutions for oil &amp; gas, defense, power and other major industries since 2008.', img='img/site-aerial.webp')}
<section class="sec ab-intro">
  <div class="ab-lede"><h2 class="h-l">Formed to serve the industry with a difference.</h2></div>
  <div class="prose">
    <p>Agrim Projects Services was established in 2008 to offer a wide range of products, services and engineering solutions for oil &amp; gas, defense, power and many other major industries. We specialise in welding, prime power generation, power distribution, and specialised cutting and grinding.</p>
    <p>A difference in quality, customer satisfaction and performance. Agrim provides affordable products, materials, logistics and human resources services to the energy, defense and mining sectors in the Middle East and Africa.</p>
    <p>We work closely with each client to understand their objectives, environment and challenges, then customise a set of services to meet the commercial and technical goals of the project. Every project gets a detailed execution plan and health and safety policy, so that schedule, safety and cost targets are met alongside quality workmanship.</p>
  </div>
</section>
<section class="sec areas">
  <h2 class="h-s">Four areas we focus on</h2>
  <ol class="area-grid">{''.join(f'<li><span class="num">0{i}</span><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(areas, 1))}</ol>
</section>
<section class="sec mv">
  <article class="mv-card mv-red"><h2>Our mission</h2><p>To deliver customised solutions that meet our clients’ needs at a price they can afford, and to keep growing our reputation for excellent project management, cost-effective and innovative solutions, and installations accepted as the best quality by every client.</p></article>
  <article class="mv-card mv-navy"><h2>Our vision</h2><p>To become the most reliable company in Kuwait by offering quality products and services from the world’s best manufacturers.</p></article>
</section>
<section class="sec about ab-more">
  <div class="ab-copy">
    <h2 class="h-l">Our expertise</h2>
    <p>Agrim is highly specialised in project support services: HR solutions, life support services, materials supply, facility construction and management.</p>
    <p>With more than 15 years in project support, trading and fabrication, Agrim is ready to take on challenging projects.</p>
    <a class="btn btn-r" href="services.html">Our services<span class="ar">→</span></a>
  </div>
  <div class="ab-grid">
    <img class="ab-ph" src="img/svc-fabrication.webp" alt="Fabrication bay at Agrim’s workshop" width="480" height="360" loading="lazy">
    <div class="stat s-red"><span>Happy clients</span><b data-count="100" data-suffix="+">100+</b></div>
    <div class="stat s-navy"><span>In Kuwait since</span><b>2008</b></div>
    <div class="stat s-white"><span>9001:2015 certified</span><b>ISO</b></div>
  </div>
</section>
<section class="sec logo-story">
  <div class="ls-mark"><img src="img/logo-mark.png?v=2" alt="Agrim logo" width="174" height="192" loading="lazy"></div>
  <div><h2 class="h-s">Our logo</h2><p>The Agrim logo comes from the forward-moving dhow, Kuwait’s traditional trading ship. The letter “A” is shaped from the dhow’s sail. The blue and red rings around it are dynamic rings: our energy, forward thinking and openness to new ideas.</p></div>
</section>
{cta(R, 'We help you build your dreams.')}
</main>
'''
    write('about.html', head(R, 'About us · Agrim Projects Services', 'Agrim Projects Services, Kuwait: established 2008, ISO 9001:2015. Mission, vision, expertise and the story behind our logo.') + body + footer(R))


def svc_cards(R):
    return ''.join(f'''<article class="card">
        <div class="ph"><img src="{R}{img}" alt="" width="480" height="360" loading="lazy"><span class="num">0{i}</span></div>
        <h3>{E(t)}</h3><p>{E(line)}</p>
        <a class="more" href="{R}services/{k}.html">Read more<span class="ar">→</span><span class="vh"> about {E(t)}</span></a>
      </article>''' for i, (k, t, img, line) in enumerate(SERVICES, 1))


def build_services():
    R = ''
    body = f'''{page_hero(R, 'services.html', 'Services', 'Facility management, fabrication, HR &amp; life support and equipment rentals, delivered by our teams across Kuwait.', img='img/banner-2.webp')}
<section class="svc svc-page">
  <div class="svc-panel"><div class="svc-grid">{svc_cards(R)}</div></div>
</section>
{cta(R)}
</main>
'''
    write('services.html', head(R, 'Services · Agrim Projects Services', 'Equipment rentals, steel fabrication, HR & life support and facility management in Kuwait.') + body + footer(R))
    R = '../'
    for k, t, img, line in SERVICES:
        s = SVC_BODY.get(k, {})
        others = ''.join(f'<li><a href="{kk}.html">{E(tt)}<span aria-hidden="true">→</span></a></li>' for kk, tt, _, _ in SERVICES if kk != k)
        q = f'contact.html?subject={quote(t)}'
        body = f'''{page_hero(R, 'services.html', t, E(line), crumbs=[('services.html', 'Services')], img=img)}
<section class="sec detail">
  <article class="prose">{tidy(s.get('body', ''), s.get('name')) or f'<p>{E(line)}</p>'}</article>
  <aside class="side">
    <div class="side-box side-red"><h2>Talk to our team</h2><p>Tell us the scope, location and dates and we’ll come back with a proposal.</p>
      <a class="btn btn-w" href="{R}{q}">Request a proposal<span class="ar ar-r">→</span></a>
      <a class="side-link" href="tel:{TEL_OFFICE}">Call +965 66976206</a></div>
    <div class="side-box"><h2>Other services</h2><ul class="side-list">{others}</ul></div>
  </aside>
</section>
{cta(R)}
</main>
'''
        write(f'services/{k}.html', head(R, f'{t} · Agrim Projects Services', line) + body + footer(R))


def build_products():
    R = ''
    chips = f'<button type="button" class="f-chip" aria-pressed="true" data-f="all">All <span>{len(DATA["products"])}</span></button>' + ''.join(
        f'<button type="button" class="f-chip" aria-pressed="false" data-f="{c[0]}">{E(c[1])} <span>{CAT_COUNT[c[0]]}</span></button>' for c in CATS if CAT_COUNT[c[0]])
    body = f'''{page_hero(R, 'products', 'All products', 'Welding, power, cutting, PPE, valves and environmental products from the world’s foremost manufacturers, stocked in Kuwait.', img='img/banner-1.webp')}
<section class="sec catalog" data-catalog>
  <div class="f-bar">
    <div class="f-chips" role="group" aria-label="Filter by category">{chips}</div>
    <label class="f-search"><span class="vh">Search products</span><input type="search" placeholder="Search products" autocomplete="off"></label>
  </div>
  <p class="f-count" aria-live="polite"></p>
  <div class="p-grid">{''.join(pcard(R, p) for p in DATA['products'])}</div>
  <p class="f-empty" hidden>No products match. Try another word, or <a href="contact.html">ask our team</a>.</p>
</section>
{cta(R, 'Can’t find what you need?', 'We source from 15 international brands. Send us the specification and we’ll quote.')}
</main>
'''
    write('products.html', head(R, 'All products · Agrim Projects Services', 'Browse welding, power, cutting, PPE, valve and environmental products supplied by Agrim in Kuwait.') + body + footer(R))

    R = '../'
    for slug, title, line, intro, img in CATS:
        items = [p for p in DATA['products'] if p['cat'] == slug]
        grid = (f'<div class="p-grid">{"".join(pcard(R, p) for p in items)}</div>' if items else
                f'<div class="empty-box"><p>{E(intro)}</p><a class="btn btn-r" href="{R}contact.html?subject=Lifting%20equipment">Ask about lifting equipment<span class="ar">→</span></a></div>')
        other = ''.join(f'<a class="o-cat" href="{c[0]}.html"><b>{E(c[1])}</b><span>{CAT_COUNT[c[0]] or "Enquire"}{" products" if CAT_COUNT[c[0]] else ""}</span></a>' for c in CATS if c[0] != slug)
        body = f'''{page_hero(R, 'business', title, E(line), crumbs=[('products.html', 'Business')], cls='hero-cat')}
<section class="sec catalog">
  {f'<p class="cat-intro">{E(intro)}</p>' if items else ''}
  {grid}
</section>
<section class="sec o-cats"><h2 class="h-s">Other categories</h2><div class="o-grid">{other}</div></section>
{cta(R)}
</main>
'''
        write(f'business/{slug}.html', head(R, f'{title} · Agrim Projects Services', f'{title} products from Agrim Projects Services, Kuwait. {intro}') + body + footer(R))

    for p in DATA['products']:
        c = CAT[p['cat']]
        rel = [x for x in DATA['products'] if x['cat'] == p['cat'] and x['slug'] != p['slug']][:4]
        wa = f'https://wa.me/{WA}?text=' + quote(f'Hello Agrim, I would like a quote for: {p["name"]}')
        img = f'<img src="../{p["img"]}" alt="{E(p["name"])}" width="{p.get("w", 800)}" height="{p.get("h", 800)}">' if p.get('img') else ''
        body = f'''{page_hero(R, 'business', p['name'], '', crumbs=[('products.html', 'Business'), (f'business/{c[0]}.html', c[1])], cls='hero-prod', slim=True)}
<section class="sec pd">
  <div class="pd-ph">{img}</div>
  <div class="pd-info">
    <a class="pd-cat" href="../business/{c[0]}.html">{E(c[1])}</a>
    <h1 class="h-m">{E(p['name'])}</h1>
    <div class="prose pd-short">{tidy(p['short'])}</div>
    <div class="acts">
      <a class="btn btn-r" href="../contact.html?product={quote(p['name'])}">Request a quote<span class="ar">→</span></a>
      <a class="btn btn-wa" href="{wa}" target="_blank" rel="noopener">{svg('WhatsApp')}WhatsApp</a>
    </div>
    <p class="pd-note">In stock in Kuwait or supplied to order. Call <a href="tel:{TEL_STORE}">+965 65569002</a> (store) for availability.</p>
  </div>
</section>
{f'<section class="sec pd-body"><h2 class="h-s">Product details</h2><article class="prose">{tidy(p["body"], p["name"])}</article></section>' if p['body'] else ''}
{f'<section class="sec related"><div class="head"><h2 class="h-s">More in {E(c[1])}</h2><a class="btn btn-line" href="../business/{c[0]}.html">View all</a></div><div class="p-grid">{"".join(pcard(R, x) for x in rel)}</div></section>' if rel else ''}
</main>
'''
        desc = re.sub(r'\s+', ' ', html.unescape(re.sub('<[^>]+>', ' ', p['short'])))[:155]
        write(f'products/{p["slug"]}.html', head(R, f'{p["name"]} · Agrim Projects Services', desc or p['name']) + body + footer(R))


def brand_logo(name):
    ext = 'svg' if os.path.exists(f'img/brands/{name}.svg') else 'png'
    return f'img/brands/{name}.{ext}?v=2'  # bump when logo files are replaced


def build_company():
    R = ''
    cards = ''.join(f'<article class="as-card"><div class="as-logo"><img src="{brand_logo(logo)}" alt="{E(n)} logo" loading="lazy"></div><h2>{E(n)}</h2><p>{E(d)}</p></article>' for n, logo, d in ASSOCIATES)
    body = f'''{page_hero(R, 'associates.html', 'International Associates', 'We represent some of the world’s foremost manufacturers in Kuwait, as stockist, distributor and service partner.', img='img/banner-1.webp')}
<section class="sec"><div class="as-grid">{cards}</div></section>
{cta(R)}
</main>
'''
    write('associates.html', head(R, 'International Associates · Agrim Projects Services', 'Ador, E.H. Wachs, Mahindra Powerol, Saint-Gobain, Energon, Shalimar and more brands Agrim represents in Kuwait.') + body + footer(R))

    cards = ''.join(f'<article class="gc-card"><span class="gc-i" aria-hidden="true">{E("".join(w[0] for w in n.split()[:2]))}</span><h2>{E(n)}</h2><p>{E(d)}</p></article>' for n, d in GROUP)
    body = f'''{page_hero(R, 'group-companies.html', 'Group Companies', 'The wider group behind Agrim: contracting, fabrication, environment, chemicals, food and finance.')}
<section class="sec"><div class="gc-grid">{cards}</div></section>
{cta(R)}
</main>
'''
    write('group-companies.html', head(R, 'Group Companies · Agrim Projects Services', 'Companies in the Agrim group in Kuwait.') + body + footer(R))

    # equal visual weight: wide logos get less height, square ones more (same rule as the brand strip)
    tiles = ''.join(f'<li><img src="img/clients/{f}.webp" alt="{E(n)}" width="{w}" height="{h}" style="height:{round(min(76, (5600 * h / w) ** .5))}px" loading="lazy"></li>' for f, n, w, h in CLIENTS)
    body = f'''{page_hero(R, 'clients.html', 'Our Clients', 'More than 100 clients across oil &amp; gas, construction, cement, retail and security trust Agrim with their projects. Here are some of them.', img='img/site-aerial.webp')}
<section class="sec"><ul class="cl-grid">{tiles}</ul></section>
<section class="sec quote">{quote_card()}</section>
{cta(R, 'Join our client list.')}
</main>
'''
    write('clients.html', head(R, 'Our Clients · Agrim Projects Services', 'KOC, KNPC, Kuwait Cement, Alghanim and more clients of Agrim Projects Services.') + body + footer(R))


def quote_card():
    figs = ''.join(f'''<figure{' class="is-on"' if i == 0 else ' hidden'}>
        <blockquote><p>{E(q.split('. ')[0].rstrip('.'))}.</p>{f'<p class="q-more">{E(". ".join(q.split(". ")[1:]))}</p>' if '. ' in q else ''}</blockquote>
        <figcaption><span class="av" aria-hidden="true">{E("".join(w[0] for w in n.replace("Mr. ", "").split()[:2]))}</span><span><b>{E(n)}</b>{E(r)}</span></figcaption>
      </figure>''' for i, (n, r, q) in enumerate(TESTIMONIALS))
    return f'''<div class="q-card">
    <span class="q-mark" aria-hidden="true">“</span>
    <div class="q-slides">{figs}</div>
    <div class="q-nav"><button class="circ circ-o" type="button" data-q="-1" aria-label="Previous testimonial">←</button><button class="circ circ-r" type="button" data-q="1" aria-label="Next testimonial">→</button></div>
  </div>'''


def form_field(name, label, kind='text', req=False, extra='', full=False):
    star = ' <span aria-hidden="true">*</span>' if req else ''
    attrs = f' required aria-required="true"' if req else ''
    if kind == 'textarea':
        ctl = f'<textarea id="f-{name}" name="{name}" rows="5"{attrs}{extra}></textarea>'
    elif kind == 'select':
        ctl = f'<select id="f-{name}" name="{name}"{attrs}>{extra}</select>'
    else:
        ctl = f'<input id="f-{name}" name="{name}" type="{kind}"{attrs}{extra}>'
    return f'<div class="fld{" fld-full" if full else ""}"><label for="f-{name}">{label}{star}</label>{ctl}<p class="fld-err" id="e-{name}" aria-live="polite"></p></div>'


def build_people():
    R = ''
    cards = ''.join(f'<figure class="t-card"><blockquote>“{E(q)}”</blockquote><figcaption><span class="av" aria-hidden="true">{E("".join(w[0] for w in n.replace("Mr. ", "").split()[:2]))}</span><span><b>{E(n)}</b>{E(r)}</span></figcaption></figure>' for n, r, q in TESTIMONIALS)
    form = f'''<form class="form-card" data-form="feedback" novalidate>
    <h2 class="h-s">Send your feedback</h2><p class="form-sub">Worked with us? Tell us how we did. Your message opens in your email app, ready to send.</p>
    <div class="fld-grid">
      {form_field('name', 'Your name', req=True, extra=' autocomplete="name"')}
      {form_field('company', 'Company', extra=' autocomplete="organization"')}
      {form_field('message', 'Your feedback', 'textarea', req=True, full=True)}
    </div>
    <div class="acts"><button class="btn btn-r" type="submit" data-via="mail">Send feedback<span class="ar">→</span></button></div>
  </form>'''
    body = f'''{page_hero(R, 'testimonials.html', 'Testimonials', 'What clients say about working with Agrim.')}
<section class="sec"><div class="t-grid">{cards}</div></section>
<section class="sec">{form}</section>
</main>
'''
    write('testimonials.html', head(R, 'Testimonials · Agrim Projects Services', 'Client feedback for Agrim Projects Services, Kuwait.') + body + footer(R))

    filters = ['All'] + list(dict.fromkeys(g[2] for g in GALLERY))
    chips = ''.join(f'<button type="button" class="f-chip" aria-pressed="{"true" if f == "All" else "false"}" data-f="{f.lower()}">{f}</button>' for f in filters)
    items = ''.join(f'<li data-cat="{c.lower()}"><button type="button" class="g-item" data-full="{s}" data-cap="{E(cap)}"><img src="{s}" alt="{E(cap)}" loading="lazy"><span>{E(cap)}</span></button></li>' for s, cap, c in GALLERY)
    body = f'''{page_hero(R, 'gallery.html', 'Gallery', 'Our workshops, fleet and teams at work across Kuwait.')}
<section class="sec gallery" data-gallery>
  <div class="f-chips" role="group" aria-label="Filter photos">{chips}</div>
  <ul class="g-grid">{items}</ul>
</section>
<dialog class="lightbox" aria-label="Photo viewer"><figure><img src="" alt=""><figcaption></figcaption></figure>
  <button class="lb-x" type="button" aria-label="Close">✕</button><button class="lb-p circ" type="button" aria-label="Previous photo">←</button><button class="lb-n circ" type="button" aria-label="Next photo">→</button></dialog>
{cta(R)}
</main>
'''
    write('gallery.html', head(R, 'Gallery · Agrim Projects Services', 'Photos of Agrim’s fabrication, rental fleet, equipment and teams in Kuwait.') + body + footer(R))


def fmt(d):
    y, m, dd = map(int, d.split('-')); return date(y, m, dd).strftime('%-d %b %Y')


def acard(R, a):
    img = f'<img src="{R}{a["img"]}" alt="" width="{a.get("w", 1200)}" height="{a.get("h", 630)}" loading="lazy">' if a.get('img') else f'<img class="a-ph-logo" src="{R}img/logo-mark.png?v=2" alt="" width="174" height="192" loading="lazy">'
    return f'<a class="a-card" href="{R}knowledge/{a["slug"]}.html"><span class="a-ph">{img}</span><span class="a-meta"><time datetime="{a["date"]}">{fmt(a["date"])}</time><h3>{E(a["title"])}</h3><span class="a-ex">{E(a["excerpt"][:150].rsplit(" ", 1)[0])}…</span></span></a>'


def build_knowledge():
    R = ''
    arts = DATA['articles']
    body = f'''{page_hero(R, 'knowledge.html', 'Knowledge Center', 'Guides on generators, welding and cutting from the Agrim team: sizing, rental terms, costs and safety.')}
<section class="sec"><div class="a-grid">{''.join(acard(R, a) for a in arts)}</div></section>
{cta(R)}
</main>
'''
    write('knowledge.html', head(R, 'Knowledge Center · Agrim Projects Services', 'Articles on diesel generators, welding equipment and pipe cutting in Kuwait.') + body + footer(R))
    R = '../'
    for a in arts:
        more = [x for x in arts if x['slug'] != a['slug']][:3]
        cover = f'<img class="art-cover" src="../{a["img"]}" alt="" width="{a.get("w", 1200)}" height="{a.get("h", 630)}">' if a.get('img') else ''
        body = f'''{page_hero(R, 'knowledge.html', a['title'], f'<time datetime="{a["date"]}">{fmt(a["date"])}</time> · Agrim Projects Services', crumbs=[('knowledge.html', 'Knowledge Center')], cls='hero-art')}
<section class="sec art">{cover}<article class="prose">{tidy(a['body'])}</article></section>
<section class="sec related"><div class="head"><h2 class="h-s">More from the Knowledge Center</h2><a class="btn btn-line" href="../knowledge.html">All articles</a></div><div class="a-grid">{''.join(acard(R, x) for x in more)}</div></section>
{cta(R)}
</main>
'''
        write(f'knowledge/{a["slug"]}.html', head(R, f'{a["title"]} · Agrim Projects Services', a['excerpt'][:155]) + body + footer(R))


def build_contact():
    R = ''
    topics = ['General enquiry', 'Request a quote', 'Equipment rental', 'Fabrication', 'HR & life support', 'Facility management', 'Lifting equipment', 'Feedback']
    opts = ''.join(f'<option>{E(t)}</option>' for t in topics)
    body = f'''{page_hero(R, 'contact.html', 'Contact us', 'Tell us what your project needs. We reply within one working day, Saturday to Thursday.')}
<section class="sec contact-pg">
  <form class="form-card" data-form="contact" novalidate>
    <h2 class="h-s">Send us a message</h2>
    <p class="form-sub">Fields marked * are required. Choose how to send: your email app or WhatsApp opens with the message ready.</p>
    <div class="fld-grid">
      {form_field('name', 'Your name', req=True, extra=' autocomplete="name"')}
      {form_field('company', 'Company', extra=' autocomplete="organization"')}
      {form_field('phone', 'Mobile', 'tel', req=True, extra=' autocomplete="tel" inputmode="tel" placeholder="+965"')}
      {form_field('email', 'Email', 'email', extra=' autocomplete="email"')}
      {form_field('subject', 'Subject', 'select', extra=opts)}
      {form_field('product', 'Product or service', extra=' placeholder="Optional"')}
      {form_field('message', 'Your message', 'textarea', req=True, full=True)}
    </div>
    <div class="acts"><button class="btn btn-r" type="submit" data-via="mail">Send by email<span class="ar">→</span></button><button class="btn btn-wa" type="submit" data-via="wa">{svg('WhatsApp')}Send on WhatsApp</button></div>
    <p class="form-ok" role="status" hidden>Thanks. Your message is ready in your email or WhatsApp app: press send there and our team will reply within one working day.</p>
  </form>
  <aside class="ct-side">
    <div class="side-box side-navy">
      <h2>Call us</h2>
      <a class="big-link" href="tel:{TEL_OFFICE}"><small>Office</small>+965 66976206</a>
      <a class="big-link" href="tel:{TEL_STORE}"><small>Store</small>+965 65569002</a>
      <a class="big-link" href="mailto:{MAIL}"><small>Email</small>{MAIL}</a>
      <p class="hrs">Saturday – Thursday, 8.00am to 4.30pm</p>
    </div>
    <div class="side-box">
      <h2>Visit us</h2>
      <a class="addr" href="{MAP_OFFICE}" target="_blank" rel="noopener"><b>Office</b>A12, Al Habdan Tower, Mangaf 53704<span>Open in Maps →</span></a>
      <a class="addr" href="{MAP_STORE}" target="_blank" rel="noopener"><b>Store &amp; yard</b>Yard 119, MRC, Mina Abdullah, Ahmadi Governorate 65452<span>Open in Maps →</span></a>
    </div>
  </aside>
</section>
<section class="sec map-sec"><iframe title="Map: Agrim store at Mina Abdullah" src="https://www.google.com/maps?q=Mina+Abdullah+Kuwait&amp;output=embed" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe></section>
</main>
'''
    write('contact.html', head(R, 'Contact us · Agrim Projects Services', 'Call, email or message Agrim Projects Services in Mangaf and Mina Abdullah, Kuwait.') + body + footer(R))


def build_404():
    R = '/Buyagrim/'  # GitHub Pages serves 404.html for any path, so links must be absolute to the project site
    body = f'''{page_hero(R, '', 'Page not found', 'The page you were looking for has moved or no longer exists.')}
<section class="sec"><div class="acts"><a class="btn btn-r" href="{R}index.html">Back to home<span class="ar">→</span></a><a class="btn btn-line" href="{R}products.html">Browse products</a></div></section>
</main>
'''
    write('404.html', head(R, 'Page not found · Agrim Projects Services', 'Page not found.') + body + footer(R))


if __name__ == '__main__':
    for d in ('products', 'business', 'knowledge', 'services'):
        for f in glob.glob(f'{d}/*.html'): os.remove(f)  # drop pages for items removed from the data
    build_index(); build_about(); build_services(); build_products(); build_company(); build_people(); build_knowledge(); build_contact(); build_404()
    print('built', len(glob.glob('*.html')) + sum(len(glob.glob(f'{d}/*.html')) for d in ('products', 'business', 'knowledge', 'services')), 'pages')
