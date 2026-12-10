"""Generates every token output from tokens.json. Edit tokens.json, then run: python3 build.py"""
import json, os
t=json.load(open('tokens.json'))
P=t['primitive']
os.makedirs('dist',exist_ok=True)

def resolve(ref):
    if ref=='white': return P['white']
    if ref.startswith('rgba'): return ref
    a,b=ref.split('.',1)
    return P[a][b]
def cssref(ref):
    if ref=='white': return 'var(--white)'
    if ref.startswith('rgba'): return ref
    a,b=ref.split('.',1)
    if a=='status': return f'var(--{b})'
    return f'var(--{"n" if a=="neutral" else a}-{b})'

# ---------- CSS ----------
o=['/* MedAsk / MedSyn design tokens. Generated from tokens.json. Do not edit by hand. */','',':root {','  color-scheme: light;','','  /* Layer 1: primitives */']
for scale in ('blue','teal','neutral'):
    pre='n' if scale=='neutral' else scale
    o.append('  '+' '.join(f'--{pre}-{k}:{v};' for k,v in P[scale].items()))
for k,v in P['status'].items(): o.append(f'  --{k}:{v};')
o.append(f'  --white:{P["white"]};')
o+=['','  /* Spacing. Names match the Figma kit (3. Spacing) */']
o.append('  '+' '.join(f'--spacing-{k}:{v}px;' for k,v in t['spacing'].items()))
o+=['','  /* Radius. Names match the Figma kit (2. Radius) */','  '+' '.join(f'--radius-{k}:{v}px;' for k,v in t['radius'].items())]
o+=['','  /* Shadow (dark mode keeps the same values; they read as depth, not light) */','  '+' '.join(f'--shadow-{k}:{v};' for k,v in t['shadow'].items())]
o+=['','  /* Fonts */']
for k,v in t['fontStack'].items(): o.append(f'  --font-{k}:{v};')
o+=['','  /* Type scale: size / line height */']
for k,(s,l,_) in t['type'].items(): o.append(f'  --{k}-size:{s}px; --{k}-line:{l}px;')
def sem(mode,indent='  '):
    return [f'{indent}--{k}:{cssref(v)};' for k,v in t['semantic'][mode].items()]
o+=['','  /* Layer 2: semantic roles, light */']+sem('light')
o+=['}','','/* Dark mode: set data-theme="dark" on <html>, or follow the OS when no theme is set */','[data-theme="dark"] {','  color-scheme: dark;']+sem('dark')+['}','','@media (prefers-color-scheme: dark) {','  :root:not([data-theme="light"]) {','    color-scheme: dark;']+sem('dark','    ')+['  }','}','']
# component layer
o+=['/* Layer 3: component tokens */',':root {',
 '  '+' '.join((f'--{k}:var(--radius-{v});' if isinstance(v,str) else f'--{k}:{v}px;') for k,v in t['component'].items()),'}','']
open('dist/tokens.css','w').write('\n'.join(o))

# ---------- Tailwind v4 ----------
w=['/* Tailwind v4: import after tailwindcss. Generated from tokens.json. */','@theme {','  --color-*: initial;']
for scale in ('blue','teal','neutral'):
    for k,v in P[scale].items(): w.append(f'  --color-{scale}-{k}: {v};')
w.append(f'  --color-white: {P["white"]};')
for k in t['semantic']['light']:
    w.append(f'  --color-{k}: var(--{k});')
for k,v in t['fontStack'].items(): w.append(f'  --font-{k}: {v};')
for k,(s,l,_) in t['type'].items(): w.append(f'  --text-{k}: {s}px;\n  --text-{k}--line-height: {l}px;')
for k,v in t['radius'].items(): w.append(f'  --radius-{k}: {v}px;')
w.append('}')
open('dist/tailwind.theme.css','w').write('\n'.join(w)+'\n')

# ---------- Tailwind v3 ----------
# Figma kit naming: each utility has its own namespace, so text-primary, bg-primary and
# border-primary are three different roles. Raw scales stay available as blue-*, teal-*, neutral-*.
v=lambda k:f'var(--{k})'
TEXT={'primary':'text-primary','secondary':'text-secondary','tertiary':'text-tertiary','quaternary':'text-quaternary',
 'on-action':'button-primary-fg','link':'text-link','accent':'text-accent','inverse':'text-inverse',
 'warn':'text-warning-primary','error':'text-error-primary','ok':'text-success-primary','badge-textbook':'text-badge-textbook','badge-journal':'text-badge-journal','badge-guideline':'text-badge-guideline','warn-icon':'fg-warning-primary','error-icon':'fg-error-primary','ok-icon':'fg-success-primary','info-icon':'text-info-icon','brand-secondary':'text-brand-secondary','badge-brand':'text-badge-brand','badge-gray':'text-badge-gray'}
BG={'primary':'bg-primary','secondary':'bg-secondary','tertiary':'bg-tertiary','quaternary':'bg-quaternary',
 'action':'button-primary-bg','action-hover':'button-primary-bg_hover','accent':'bg-accent','accent-subtle':'bg-accent-subtle','inverse':'bg-inverse','overlay':'bg-overlay',
 'warn':'bg-warning-primary','safety':'bg-safety','error':'bg-error-primary','ok':'bg-success-primary','info':'bg-info','cite-on-tint':'bg-cite-on-tint','error-solid':'bg-error-solid','error-solid-hover':'bg-error-solid_hover','warn-solid':'fg-warning-primary','ok-solid':'fg-success-primary',
 'badge-textbook':'bg-badge-textbook','badge-journal':'bg-badge-journal','badge-guideline':'bg-badge-guideline','badge-brand':'bg-badge-brand','badge-gray':'bg-badge-gray'}
# Kit names: border-primary is the strongest grey, tertiary the faintest. CSS variable names are unchanged.
BORDER={'DEFAULT':'border-secondary','primary':'border-primary','secondary':'border-secondary','tertiary':'border-tertiary',
 'action':'button-primary-bg','focus':'focus-ring','accent':'border-accent','accent-subtle':'border-accent-subtle','brand':'border-brand','badge-brand':'border-badge-brand','badge-gray':'border-badge-gray','warn':'fg-warning-primary','error':'fg-error-primary','ok':'fg-success-primary'}
BORDER_MIX={'warn':'fg-warning-primary','error':'fg-error-primary','ok':'fg-success-primary'}
cfg={'colors':{},'textColor':{k:v(x) for k,x in TEXT.items()},'backgroundColor':{k:v(x) for k,x in BG.items()},
 'borderColor':{**{k:v(x) for k,x in BORDER.items()},**{k:f'color-mix(in srgb, var(--{x}) 40%, transparent)' for k,x in BORDER_MIX.items()}},'ringColor':{'focus':v('focus-ring'),'action':v('button-primary-bg')},
 'fontFamily':{},'fontSize':{},'borderRadius':{},'boxShadow':{}}
for scale in ('blue','teal','neutral'): cfg['colors'][scale]=P[scale]
cfg['colors'].update({'white':P['white'],'transparent':'transparent','current':'currentColor','black':'#000000'})
for k,val in t['fontStack'].items(): cfg['fontFamily'][k]=[x.strip().strip('"') for x in val.split(',')]
cfg['fontFamily']['sans']=cfg['fontFamily']['ui']
for k,(sz,l,_) in t['type'].items(): cfg['fontSize'][k.replace('text-','')]=[f'{sz}px',{'lineHeight':f'{l}px'}]
for k,val in t['radius'].items(): cfg['borderRadius'][k]=f'{val}px'
for k,val in t['shadow'].items(): cfg['boxShadow'][k]=v('shadow-'+k)
cfg['boxShadow']['focus']='0 0 0 4px color-mix(in srgb, var(--focus-ring) 24%, transparent)'
open('dist/tailwind.preset.cjs','w').write('// Tailwind v3 preset. Generated from tokens.json.\n// Use: presets: [require("./tailwind.preset.cjs")] and load tokens.css.\n// Semantic colours are CSS variables, so dark mode needs no dark: classes.\n// Colour utilities: text-primary, bg-secondary, border-strong, bg-action, text-accent, etc.\nmodule.exports = { theme: { colors: '+json.dumps(cfg.pop('colors'),indent=2)+', extend: '+json.dumps(cfg,indent=2)+' } };\n')

# ---------- React Native / TypeScript ----------
def block(mode): return {k:resolve(v) for k,v in t['semantic'][mode].items()}
ts=['// Generated from tokens.json. Do not edit by hand.','export const palette = '+json.dumps({s:P[s] for s in ('blue','teal','neutral')},indent=2)+' as const;','',
 'export const colors = {','  light: '+json.dumps(block('light'),indent=4)+' as const,','  dark: '+json.dumps(block('dark'),indent=4)+' as const,','};','',
 'export const spacing = '+json.dumps({k:v for k,v in t['spacing'].items()})+' as const;',
 'export const radius = '+json.dumps(t['radius'])+' as const;',
 'export const type = '+json.dumps({k:{'size':s,'line':l} for k,(s,l,_) in t['type'].items()},indent=2)+' as const;',
 '// iOS uses the system font (leave fontFamily unset); Android uses Roboto.',
 'export const fonts = {ios:"System", android:"Roboto", wordmark:"Poppins"} as const;',
 'export type ThemeName = "light" | "dark";','']
open('dist/tokens.native.ts','w').write('\n'.join(ts))

# ---------- Android / iOS notes: Style Dictionary style flat JSON ----------
flat={'light':block('light'),'dark':block('dark')}
json.dump(flat,open('dist/semantic.resolved.json','w'),indent=2)
print('built:',os.listdir('dist'))
