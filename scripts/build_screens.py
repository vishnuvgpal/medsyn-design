"""Turns the capture output into public/screens/*.webp and src/data/screens.json.
Usage: python3 scripts/build_screens.py <capture-output-dir>"""
import json, os, sys
from PIL import Image

src = sys.argv[1]
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
states = json.load(open(f'{src}/states.json'))
DROP = {'s8-delete-report'}  # same picture as P5 "Delete confirm"
PATIENT_EXTRA = {'s4-patient', 'c9-collapsed-patient'}
GROUPS = ['Sign-in and onboarding', 'Chat', 'Settings', 'App shell', 'Patients']

def group_of(s):
    if s['screenId'].startswith('P') or s['id'] in PATIENT_EXTRA: return 'Patients'
    return {'A': 'Sign-in and onboarding', 'C': 'Chat', 'T': 'Settings', 'S': 'App shell'}[s['screenId'][0]]

out = {g: [] for g in GROUPS}
count = 0
for s in states:
    if s['id'] in DROP: continue
    views = [v for v in ('web', 'mobile') if os.path.exists(f"{src}/{v}-light/{s['id']}.png")]
    g = group_of(s)
    screen = next((x for x in out[g] if x['id'] == s['screenId']), None)
    if not screen:
        screen = {'id': s['screenId'], 'name': s['screen'], 'states': []}; out[g].append(screen)
    screen['states'].append({'id': s['id'], 'label': s['label'], 'views': views})
    for v in views:
        for theme in ('light', 'dark'):
            dest = f'{root}/public/screens/{v}-{theme}'; os.makedirs(dest, exist_ok=True)
            im = Image.open(f"{src}/{v}-{theme}/{s['id']}.png").convert('RGB')
            im.save(f"{dest}/{s['id']}.webp", 'WEBP', quality=82, method=6); count += 1
data = [{'name': g, 'screens': out[g]} for g in GROUPS]
json.dump(data, open(f'{root}/src/data/screens.json', 'w'), indent=1)
total = sum(len(x['states']) for g in data for x in g['screens'])
print('states', total, 'screens', sum(len(g['screens']) for g in data), 'images', count)
for g in data: print(' ', g['name'], len(g['screens']), sum(len(x['states']) for x in g['screens']))
