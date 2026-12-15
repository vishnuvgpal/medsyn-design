"""Turns the Figma export of the mobile app screens into public/mobile/*.webp and
src/data/mobile-screens.json.

The export is the zip files Figma produces from File > Export, with every screen frame set to
PNG at 2x and the suffix "__<node id>". Entry names look like
  "Android / A1 Sign in / Default / Dark__2005-876.png"
Usage: python3 scripts/build_mobile.py <zip> [<zip> ...]"""
import io, json, os, re, sys, zipfile
from PIL import Image

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUPS = ['Sign-in and onboarding', 'Chat', 'Settings', 'App shell', 'Patients']
# Left out, to match the Web screens tab: states that are placeholders or depend on answers the server does not send.
DROP = {('C2', 'Answer with a diagram'), ('C2', 'Answer with a table'), ('C3', 'Sources'),
        ('C9', 'Usage near limit'), ('C9', 'Usage used up'), ('C6', 'Budget near limit'), ('C6', 'Budget used up'),
        ('C14', 'Full text'), ('A3', 'Account already exists'), ('A5', 'Expired code'), ('A5', 'Code used up'),
        ('S4', 'Conversation not found'), ('S8', 'Destructive (delete a report)')}
NOT_BUILT = {'S2', 'T7'}  # designed, no backend yet (the whole Patients group carries the same tag)

def group_of(screen_id, label):
    if screen_id.startswith('P') or (screen_id, label) == ('S4', 'Patient not found'): return 'Patients'
    if screen_id == 'K2': return 'Sign-in and onboarding'
    if screen_id == 'K1': return 'Chat'
    return {'A': 'Sign-in and onboarding', 'C': 'Chat', 'T': 'Settings', 'S': 'App shell'}[screen_id[0]]

def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

frames = {}   # (screenId, label) -> {platform-theme: (zip, entry)}
names = {}    # screenId -> screen name
order = []
for path in sys.argv[1:]:
    z = zipfile.ZipFile(path)
    for entry in z.namelist():
        # iOS frames that differ from Android sit inside a "Check difference / <screen> /" block in the file
        m = re.match(r'^(?:Check difference / [^/]+ /)?(Android|iOS) / (\S+) (.+?) / (.+?)( / Dark)?__[\d-]+\.png$', entry)
        if not m: print('SKIPPED', entry); continue
        platform, sid, sname, label, dark = m.groups()
        label = label.replace('_ ', ': ')  # the export writes ':' as '_'
        label = re.sub(r'^Mobile: (.)', lambda x: x.group(1).upper(), label)
        same = ' (same in light and dark)'
        both = label.endswith(same)
        if both: label = label[:-len(same)]
        key = (sid, label)
        if key in DROP: continue
        if key not in frames: frames[key] = {}; order.append(key)
        names.setdefault(sid, sname)
        p = platform.lower()
        frames[key][f"{p}-{'dark' if dark else 'light'}"] = (z, entry)
        if both: frames[key][f'{p}-dark'] = (z, entry)

out = {g: [] for g in GROUPS}
count = 0
for key in order:
    sid, label = key
    views = [p for p in ('android', 'ios') if f'{p}-light' in frames[key]]
    for p in views: assert f'{p}-dark' in frames[key], ('no dark frame', key, p)
    g = group_of(sid, label)
    screen = next((s for s in out[g] if s['id'] == sid), None)
    if not screen:
        screen = {'id': sid, 'name': names[sid], 'states': []}
        if sid in NOT_BUILT: screen['tag'] = 'Designed, backend not built'
        out[g].append(screen)
    state_id = slug(f'{sid}-{label}')
    assert all(s['id'] != state_id for s in screen['states']), state_id
    screen['states'].append({'id': state_id, 'label': label, 'views': views})
    for view, (z, entry) in frames[key].items():
        dest = f'{root}/public/mobile/{view}'; os.makedirs(dest, exist_ok=True)
        Image.open(io.BytesIO(z.read(entry))).convert('RGB').save(f'{dest}/{state_id}.webp', 'WEBP', quality=82, method=4)
        count += 1

def natural(screen):
    m = re.match(r'([A-Z]+)(\d+)(.*)', screen['id']); return (m.group(1), int(m.group(2)), m.group(3))
for g in ('App shell', 'Settings'): out[g].sort(key=natural)
out['Patients'].sort(key=lambda s: (s['id'][0] != 'P', natural(s)))
data = [{'name': g, 'screens': out[g]} for g in GROUPS]
json.dump(data, open(f'{root}/src/data/mobile-screens.json', 'w'), indent=1)
print('states', sum(len(s['states']) for g in data for s in g['screens']), 'screens', sum(len(g['screens']) for g in data), 'images', count)
for g in data: print(' ', g['name'], [(s['id'], len(s['states'])) for s in g['screens']])
print('android only:', [s['id'] for g in data for sc in g['screens'] for s in sc['states'] if s['views'] == ['android']])
