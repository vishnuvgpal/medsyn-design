"""Capture MedSyn states from the built Vue demo. Usage: capture.py OUT [--only id,id] [--views web-light,...]"""
import asyncio, json, sys, re, os
from playwright.async_api import async_playwright

BASE = 'http://127.0.0.1:5199'
OUT = sys.argv[1]
ONLY = None; VIEWS = ['web-light', 'web-dark', 'mobile-light', 'mobile-dark']
for i, a in enumerate(sys.argv):
    if a == '--only': ONLY = set(sys.argv[i + 1].split(','))
    if a == '--views': VIEWS = sys.argv[i + 1].split(',')
EXCLUDE = {'c2-live', 'c2-diagram', 'c2-table', 'c3-sources', 'c9-usage-near', 'c9-usage-out', 'c6-budget-near',
           'c6-budget-out', 'c14-disclaimer', 'a3-exists', 'a5-expired', 'a5-used-up', 's4-chat'}
SIZES = {'web': (1440, 900, 1), 'mobile': (390, 844, 2)}
HOLD = """(() => { const st = window.setTimeout; const hold = new Set(%s);
  window.setTimeout = (fn, d, ...a) => st(fn, hold.has(d) ? 6e5 : d, ...a); })();"""
FREEZE = '*,*::before,*::after{animation:none!important;transition:none!important;caret-color:transparent!important}'
BAD = re.compile(r'click-through|MedAsk|Apollo|Sun ?Pharma|PathLabs|Sample (answer|summary|report)', re.I)
SETTINGS_LINK = {'t5-active': '#subscription', 't5-none': '#subscription', 't9-list': '#legal', 't2-appearance': '#appearance'}

async def states(browser):
    ctx = await browser.new_context(viewport={'width': 1440, 'height': 900}); pg = await ctx.new_page()
    await pg.goto(BASE + '/states'); await pg.wait_for_selector('a.demo-states-link')
    data = await pg.evaluate("""() => [...document.querySelectorAll('.demo-states-area')].flatMap(area =>
      [...area.querySelectorAll('.demo-states-row')].flatMap(row =>
        [...row.querySelectorAll('a.demo-states-link')].map(a => ({
          area: area.querySelector('.demo-states-area-title').textContent.trim(),
          screenId: row.querySelector('.demo-states-id').textContent.trim(),
          screen: row.querySelector('.demo-states-screen').textContent.trim(),
          label: a.textContent.trim(), href: a.getAttribute('href')}))))""")
    await ctx.close()
    for s in data: s['id'] = re.search(r'demo=([^&#]+)', s['href']).group(1)
    return data

async def shoot(browser, s, view, sem, log):
    device, theme = view.split('-')
    w, h, dsf = SIZES[device]
    async with sem:
        ctx = await browser.new_context(viewport={'width': w, 'height': h}, device_scale_factor=dsf,
                                        is_mobile=(device == 'mobile'), has_touch=(device == 'mobile'))
        hold = [] if s['id'] in ('p11-paused', 'c9-rename') else [2200, 5000, 6000] + ([3000] if s['id'] == 's3-back' else [])
        await ctx.add_init_script(HOLD % json.dumps(hold))
        await ctx.grant_permissions(['clipboard-read', 'clipboard-write'])
        pg = await ctx.new_page(); errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)[:120]))
        href = s['href']
        if theme == 'dark':
            path, _, frag = href.partition('#'); href = path + '&theme=dark' + ('#' + frag if frag else '')
        note = ''
        try:
            await pg.goto(BASE + href)
            await pg.wait_for_timeout(11000 if s['screenId'] == 'C15' else 7000)
            sid = s['id']
            if device == 'mobile' and s['screenId'] in ('C9', 'T8') and sid not in ('c9-delete', 't8-confirm'):
                btn = pg.get_by_label('Open navigation')
                if await btn.count() and await btn.first.is_visible():
                    await btn.first.click(); await pg.wait_for_timeout(900); note += 'nav-opened '
                    if sid == 't8-menu':
                        item = pg.locator('.doctors-profile-menu-item')
                        if not (await item.count() and await item.first.is_visible()):
                            await pg.locator('.doctors-profile-trigger').first.click(); await pg.wait_for_timeout(600)
                        if not (await item.count() and await item.first.is_visible()): note += 'NO-NAV-BUTTON(account menu) '
                    if sid == 'c9-rename':
                        # Opening the menu ends the rename started before it was visible, so start it again.
                        await pg.wait_for_timeout(2600)
                        await pg.locator('.doctors-sidebar-chat-link.is-active .doctors-sidebar-chat-menu-trigger').first.click()
                        await pg.wait_for_timeout(400)
                        await pg.locator('.doctors-sidebar-chat-menu-item').first.click(); await pg.wait_for_timeout(500)
                    if sid == 'c9-row-menu':
                        note += 'check-row-menu '
                else: note += 'NO-NAV-BUTTON '
            if sid == 'c2-jump':
                await pg.evaluate("() => { const r = document.querySelector('.doctors-chat-active-body'); r.scrollTop = 400; }")
                await pg.wait_for_timeout(300)
                await pg.evaluate("() => { const r = document.querySelector('.doctors-chat-active-body'); r.scrollTop = 120; }")
                await pg.wait_for_timeout(500)
                if not await pg.locator('.doctors-chat-jump').count(): note += 'NO-NAV-BUTTON(jump) '
            if device == 'mobile' and (s['screenId'] in ('P3', 'P15') or (s['screenId'] == 'P5' and sid != 'p5-delete')):
                await pg.evaluate('''() => { const t = document.querySelector('.doctors-patient-tabs'); if (!t) return;
                  t.scrollIntoView({block: 'start'}); let p = t.parentElement;
                  while (p && p.scrollHeight <= p.clientHeight + 4) p = p.parentElement;
                  if (p) p.scrollTop -= 64; else window.scrollBy(0, -64); }''')
                await pg.wait_for_timeout(500); note += 'tabs-scrolled '
            if sid in SETTINGS_LINK:
                link = pg.locator(f'.doctors-settings-nav a[href="{SETTINGS_LINK[sid]}"]')
                if await link.count() and await link.first.is_visible():
                    await link.first.click(); await pg.wait_for_timeout(900); note += 'settings-link '
                else:
                    await pg.evaluate("h => document.querySelector(h)?.scrollIntoView({block:'start'})", SETTINGS_LINK[sid])
                    await pg.wait_for_timeout(600); note += 'settings-scroll '
            await pg.add_style_tag(content=FREEZE); await pg.wait_for_timeout(150)
            text = await pg.evaluate('document.body.innerText')
            m = BAD.search(text)
            if m: note += f'BADTEXT[{m.group(0)}] '
            applied = await pg.evaluate("document.documentElement.getAttribute('data-theme')")
            os.makedirs(f'{OUT}/{view}', exist_ok=True)
            await pg.screenshot(path=f'{OUT}/{view}/{sid}.png')
            log.append({'id': sid, 'view': view, 'note': note.strip(), 'theme': applied, 'errs': errs[:2], 'chars': len(text)})
        except Exception as e:
            log.append({'id': s['id'], 'view': view, 'note': 'FAILED ' + str(e)[:160], 'theme': None, 'errs': errs[:2], 'chars': 0})
        await ctx.close()

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        data = [s for s in await states(browser) if s['id'] not in EXCLUDE]
        os.makedirs(OUT, exist_ok=True); json.dump(data, open(f'{OUT}/states.json', 'w'), indent=1)
        jobs = []; sem = asyncio.Semaphore(8); log = []
        for s in data:
            if ONLY and s['id'] not in ONLY: continue
            for v in VIEWS:
                if v.startswith('web') and s['label'].startswith('Mobile:'): continue
                if v.startswith('mobile') and s['id'] in ('c9-collapsed', 'c9-collapsed-patient'): continue
                jobs.append(shoot(browser, s, v, sem, log))
        print('states', len(data), 'jobs', len(jobs), flush=True)
        await asyncio.gather(*jobs)
        if ONLY and os.path.exists(f'{OUT}/log.json'):
            old = [l for l in json.load(open(f'{OUT}/log.json')) if (l['id'], l['view']) not in {(x['id'], x['view']) for x in log}]
            log_all = old + log
        else: log_all = log
        json.dump(log_all, open(f'{OUT}/log.json', 'w'), indent=1)
        bad = [l for l in log if l['note'].startswith('FAILED') or 'BADTEXT' in l['note'] or 'NO-NAV' in l['note'] or l['errs']]
        print('done', len(log), 'flagged', len(bad)); [print(b) for b in bad[:40]]
        await browser.close()
asyncio.run(main())
