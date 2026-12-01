# Agrim Projects Services website

Static site for GitHub Pages. Every page in the root and in `business/`, `products/`, `services/` and `knowledge/` is generated: edit the sources, not the HTML.

| To change | Edit |
|---|---|
| Home page | `src/pages/index.html` |
| Nav, footer, inner pages, associates, group companies, testimonials, gallery | `src/build.py` |
| Styles / behaviour | `site.css`, `site.js` (cache-busting is automatic) |
| Products, services text, articles, client logos | the live WordPress site, then re-sync |

```bash
python3 src/sync_live.py   # pull products, articles, client logos and images from agrimprojects.com
python3 src/build.py       # regenerate every page
```

`sync_live.py` needs Pillow. The contact and feedback forms open the visitor's email app or WhatsApp with the message filled in; the site has no server of its own.
