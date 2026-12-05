"""MySlave „před a po“: z <slug>/data.json udělá
  <slug>/web/index.html   – celý nový web (náhled s žlutým pruhem)
  <slug>/index.html       – stránka s posuvníkem před/po (to se posílá klientovi)
  <slug>/porovnani.jpg    – obrázek před/po do e-mailu nebo dopisu
  <slug>/img/*.jpg        – stažené fotky firmy a snímky obrazovky
Spouští se v GitHub Actions (má přístup na internet). Použití: python3 sablona/render.py <slug> [<slug> …]
Lokálně bez internetu: fotky v data.json mohou být cesty k souborům a stary_web cesta k hotovým snímkům (viz --local)."""
import json, sys, pathlib, asyncio, hashlib, io, shutil, urllib.request, ssl
from jinja2 import Environment, FileSystemLoader
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
TPL = pathlib.Path(__file__).resolve().parent
UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
ICONS = {
 'arrow': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 'phone': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
 'check': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>',
 'pin': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s7-6.1 7-12a7 7 0 0 0-14 0c0 5.9 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>',
 'mail': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></svg>',
 'upload': '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16V4M7 9l5-5 5 5M4 20h16"/></svg>',
}
LOCAL = '--local' in sys.argv

def fetch_image(src, d):
    """Stáhne fotku (i z http://) a uloží jako JPG do <slug>/img/. Vrátí cestu relativní k <slug>/."""
    if not src:
        return src
    out = d / 'img'; out.mkdir(exist_ok=True)
    name = hashlib.sha1(src.encode()).hexdigest()[:12] + '.jpg'
    if (out / name).exists():
        return 'img/' + name
    if src.startswith(('http://', 'https://')):
        ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(src, headers={'User-Agent': UA})
        raw = urllib.request.urlopen(req, timeout=30, context=ctx).read()
    else:
        raw = (d / src).read_bytes()
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    im.thumbnail((1800, 1800), Image.LANCZOS)
    im.save(out / name, quality=86, optimize=True, progressive=True)
    return 'img/' + name

def localize(obj, d, errors):
    """Projde data a každé pole 'foto', 'foto2', 'logo' nahradí staženou kopií."""
    if isinstance(obj, dict):
        for k, v in list(obj.items()):
            if k in ('foto', 'foto2', 'logo') and isinstance(v, str) and v:
                try:
                    obj[k] = fetch_image(v, d)
                except Exception as e:
                    errors.append(f'{k}: {v} – {e}'); obj[k] = ''
            else:
                localize(v, d, errors)
    elif isinstance(obj, list):
        for v in obj:
            localize(v, d, errors)

def prefix(obj, pre):
    if isinstance(obj, dict):
        return {k: (pre + v if k in ('foto', 'foto2', 'logo') and isinstance(v, str) and v.startswith('img/') else prefix(v, pre)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [prefix(v, pre) for v in obj]
    return obj

async def build(slug):
    d = ROOT / slug
    data = json.loads((d / 'data.json').read_text())
    errors = []
    localize(data, d, errors)
    if not data['hero'].get('foto'):
        raise SystemExit(f'{slug}: chybí hlavní fotka (hero.foto) – nelze pokračovat')
    data['icons'] = ICONS
    env = Environment(loader=FileSystemLoader(str(TPL)), autoescape=True)
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        # 1) snímky současného webu (skutečné vykreslení na počítači i v mobilu)
        if LOCAL and data.get('stary_web_snimky'):
            for n in ('desktop', 'mobil'):
                shutil.copy(d / data['stary_web_snimky'][n], d / 'img' / f'stary-{n}.png')
        else:
            for n, vp, mob in [('desktop', {'width': 1440, 'height': 900}, False), ('mobil', {'width': 390, 'height': 844}, True)]:
                ctx = await b.new_context(viewport=vp, device_scale_factor=2, is_mobile=mob, has_touch=mob, ignore_https_errors=True, user_agent=None if not mob else 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1', locale='cs-CZ')
                pg = await ctx.new_page()
                try:
                    await pg.goto(data['stary_web'], wait_until='load', timeout=45000)
                except Exception as e:
                    errors.append(f'starý web {n}: {e}')
                await pg.wait_for_timeout(2500)
                await pg.screenshot(path=str(d / 'img' / f'stary-{n}.png'))
                await ctx.close()
        # 2) nový web
        (d / 'web').mkdir(exist_ok=True)
        web = env.get_template('sablona.html').render(**prefix(data, '../'), nahled=True)
        (d / 'web' / 'index.html').write_text(web)
        for n, vp, dsf, mob in [('desktop', {'width': 1440, 'height': 900}, 2, False), ('mobil', {'width': 390, 'height': 844}, 3, True)]:
            ctx = await b.new_context(viewport=vp, device_scale_factor=dsf, is_mobile=mob, has_touch=mob)
            pg = await ctx.new_page()
            if LOCAL:
                await pg.route('**/fonts.googleapis.com/**', lambda r: r.abort())
            await pg.goto((d / 'web' / 'index.html').as_uri(), wait_until='networkidle')
            await pg.evaluate("document.querySelector('.preview-bar')?.remove()")   # pruh nepatří do snímku
            await pg.wait_for_timeout(500)
            await pg.screenshot(path=str(d / 'img' / f'novy-{n}.png'))
            await ctx.close()
        # 3) JPG verze pro posuvník a obrázek před/po
        for n, w in [('stary-desktop', 1600), ('novy-desktop', 1600), ('stary-mobil', 780), ('novy-mobil', 780)]:
            im = Image.open(d / 'img' / f'{n}.png').convert('RGB'); im.thumbnail((w, 99999), Image.LANCZOS)
            im.save(d / 'img' / f'{n}.jpg', quality=84, optimize=True, progressive=True)
            (d / 'img' / f'{n}.png').unlink()
        por = env.get_template('porovnani.html').render(**data, img='img/')
        (d / '_porovnani.html').write_text(por)
        pg = await b.new_page(viewport={'width': 2400, 'height': 1350})
        if LOCAL:
            await pg.route('**/fonts.googleapis.com/**', lambda r: r.abort())
        await pg.goto((d / '_porovnani.html').as_uri(), wait_until='networkidle'); await pg.wait_for_timeout(400)
        await pg.screenshot(path=str(d / 'porovnani.png'))
        Image.open(d / 'porovnani.png').convert('RGB').save(d / 'porovnani.jpg', quality=88, optimize=True, progressive=True)
        (d / 'porovnani.png').unlink(); (d / '_porovnani.html').unlink()
        await b.close()
    # 4) stránka s posuvníkem = hlavní odkaz pro klienta
    sl = env.get_template('posuvnik.html').render(**data, img_stary_desktop='img/stary-desktop.jpg', img_novy_desktop='img/novy-desktop.jpg',
                                                  img_stary_mobil='img/stary-mobil.jpg', img_novy_mobil='img/novy-mobil.jpg')
    (d / 'index.html').write_text(sl)
    (d / 'render.log').write_text('\n'.join(errors) or 'ok')
    print(slug, 'hotovo', ('; chyby: ' + ' | '.join(errors)) if errors else '')

if __name__ == '__main__':
    for s in [a for a in sys.argv[1:] if not a.startswith('--')]:
        asyncio.run(build(s.strip('/')))
