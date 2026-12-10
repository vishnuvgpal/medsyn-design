# MedAsk / MedSyn design tokens

One source file, several outputs. Edit `tokens.json`, run `python3 build.py`, and everything in `dist/` is regenerated. Never edit `dist/` by hand.

| File | Use |
|---|---|
| `tokens.json` | Source of truth: colour scales, spacing, radius, shadows, fonts, type scale, light and dark roles. |
| `dist/tokens.css` | CSS variables for any web app (React or Vue). Load it first. |
| `dist/tailwind.preset.cjs` | Tailwind v3 preset. The doctor app uses this one. |
| `dist/tailwind.theme.css` | Tailwind v4 theme, same values. |
| `dist/tokens.native.ts` | React Native or any TypeScript consumer. Resolved light and dark colours. |
| `dist/semantic.resolved.json` | Resolved hex values per mode, for Figma variables and native iOS or Android themes. |

## Three layers

1. **Primitives:** `--blue-600`, `--teal-500`, `--n-900`. Raw scale steps. Components use roles instead, except for things that look the same in both modes (avatars, a photo panel).
2. **Roles:** `--bg-primary`, `--text-primary`, `--button-primary-bg`, `--text-accent`, `--bg-warning-primary` and so on. These switch between light and dark. **Each role's CSS variable has the same name as its Figma kit variable** (the leaf name, without the step in brackets), and the kit's code syntax shows it.
3. **Component tokens:** `--button-radius`, `--card-radius`.

## Tailwind class names (v3 preset)

Named as in the Figma kit, so code and design use the same words. Each utility has its own set: `text-primary`, `bg-primary` and `border-primary` are three different roles.

| Utility | Names |
|---|---|
| Text | `primary` `secondary` `tertiary` `quaternary` `on-action` `link` `accent` `brand-secondary` `inverse` `warn` `error` `ok` `info-icon` `badge-guideline` `badge-textbook` `badge-journal` `badge-brand` `badge-gray` |
| Background | `primary` (page) `secondary` (sidebar, panels) `tertiary` (hover, selected) `quaternary` (tracks, dividers) `action` `action-hover` `accent` `accent-subtle` `info` `inverse` `overlay` `warn` `error` `ok` `error-solid` `error-solid-hover` `badge-*` `cite-on-tint` |
| Border | `primary` (Neutral 300, strongest) `secondary` (Neutral 200, the default) `tertiary` (Neutral 100) `action` `focus` `brand` `accent` `accent-subtle` `badge-brand` `badge-gray` `warn` `error` `ok`. Same names and values as the kit. |
| Shadow | `xs` `sm` `md` `lg` `xl` `2xl` `3xl`, the kit's values. `focus` is the focus ring. |
| Type | `text-xs` 12/18, `text-sm` 14/20, `text-md` 16/24, `text-lg` 18/28, `text-xl` 20/30, `text-display-xs` 24/32 up to `text-display-lg` 48/60 |
| Radius | Same names as the Figma kit: `rounded-sm` 6, `rounded-md` 8, `rounded-xl` 12, `rounded-2xl` 16, `rounded-full`. Also defined: none 0, xxs 2, xs 4, lg 10, 3xl 20, 4xl 24. MedAsk screens use sm, md, xl, 2xl and full. |
| Spacing | CSS variables use the kit's names: `--spacing-xs` 4, `md` 8, `lg` 12, `xl` 16, `2xl` 20, `3xl` 24, `4xl` 32, `5xl` 40, `6xl` 48, `7xl` 64. Tailwind spacing classes keep the numeric scale (`p-4` is 16px), which matches the kit's primitive names (Spacing/4). |

## Text greys

| Role | Light | Dark | Use |
|---|---|---|---|
| `text-primary` | Neutral 900 | Neutral 50 | Body, answers, headings |
| `text-secondary` | Neutral 700 | Neutral 300 | Supporting text, inactive nav |
| `text-tertiary` | Neutral 600 | Neutral 400 | Captions, metadata, helper text |
| `text-quaternary` | Neutral 500 | Neutral 400 | Icons and placeholders only, never text a reader needs |

## Answer block tones

| Block | Background | Bar, icon | Meaning |
|---|---|---|---|
| Key points | `bg-accent-subtle` (Teal 50, dark: Teal at 14%) | `bg-accent` | The takeaways |
| For this patient | `bg-info` (Blue 50, dark: Blue 300 at 14%) | `text-info-icon` | Applies to this patient |
| Safety and caveats | `bg-safety` (Warning 50, dark: Warning at 12%) | `fg-warning-primary` | Cautions and monitoring. Kept separate from `bg-warning-primary`, whose dark shade is solid. |

Text inside a block is always `text-primary`. Citation chips inside a tinted block use `bg-cite-on-tint` so they stay visible.

## Status colours (same as the kit)

| Role | Light | Dark |
|---|---|---|
| Error text, tint | #C8232C on #FEF3F2 | #F97066 on #55160C |
| Warning text, tint | #B45309 (Warning 700) on #FFFAEB | #FDB022 on #4E1D09 |
| Success text, tint | #2F7D32 on #ECFDF3 | #47CD89 on #053321 |

`bg-error-solid` is Error 600 in both modes and always takes a white label (`text-white`).

## Components (same sizes as the kit)

- Buttons: `sm` 36, `md` 40, `lg` 44 high, 8px corners (`rounded-md`), 14px semibold (16px for lg), padding 12, 14, 16. Modal action buttons are lg. Secondary buttons: `bg-primary border-primary shadow-xs`.
- Inputs: 40 high (44 on single-field screens: sign-in, coupon, plan), 8px corners, 16px text, `border-primary`, `shadow-xs`, placeholder `text-quaternary`.
- Tabs: kit underline tabs. Current: `text-brand-secondary` with a 2px `border-brand` line; others `text-quaternary`. Count is a pill badge (`badge-brand` or `badge-gray`).
- Modals: 16px corners, `shadow-xl`, 24px padding, 16/24 semibold title, 14/20 tertiary body, 32px above the actions.

## Dark mode

- Set `data-theme="dark"` or `data-theme="light"` on `<html>` to force a mode. With no attribute, the device decides.
- Components need no `dark:` classes. Only the roles switch.

## Rules that come with the tokens

- Reading text is always neutral. Brand colour is never used for body text.
- Brand colour appears on actions, accents, citation chips and tinted fills.
- In dark mode, accents use the lighter steps (Teal 200 and 300, Blue 200 and 300).
- Web uses Inter, iOS uses the system font, Android uses Roboto. Newsreader is for marketing headlines only. Poppins is for the wordmark only.

## Checks

54 text, icon and focus pairs are checked in both modes, including grey text on hover rows. All pass WCAG 2 (4.5:1 text, 3:1 icons and focus). The check is in the step 1 notes; rerun it after changing a role.

## Not yet in here

- The MedSyn wordmark. It is a build flag (`VITE_BRAND=medsyn`) and a new wordmark path once the logo files arrive.
- Motion tokens.

## CSS variable names (renamed 29 Nov to match the kit)

Tailwind classes did not change. Only the variables underneath did. Old to new:
`--bg` bg-primary, `--surface` bg-secondary, `--surface-strong` bg-tertiary, `--fill` bg-quaternary,
`--border-strong` border-primary, `--border` border-secondary, `--border-subtle` border-tertiary, `--text` text-primary,
`--action` button-primary-bg, `--action-hover` button-primary-bg_hover, `--on-action` button-primary-fg, `--link` text-link, `--focus` focus-ring,
`--accent` bg-accent and border-accent, `--accent-text` text-accent, `--accent-bg` bg-accent-subtle, `--accent-border` border-accent-subtle,
`--warn-*` / `--error-*` / `--ok-*` become the kit's `bg-warning-primary`, `text-warning-primary`, `fg-warning-primary` (and error, success),
`--error-solid` bg-error-solid, `--badge-X-bg` bg-badge-X, `--badge-X-text` text-badge-X, `--info-bg` bg-info, `--info-icon` text-info-icon,
`--cite-on-tint-bg` bg-cite-on-tint, `--safety-bg` bg-safety, `--brand-text` text-brand-secondary, `--brand-line` border-brand,
`--inverse-bg` bg-inverse, `--inverse-text` text-inverse, `--overlay` bg-overlay.

Primitives keep their short names (`--blue-600`, `--n-900`).
`--bg-overlay` is a translucent colour in the app; the kit's `bg-overlay` is solid and used at reduced layer opacity.
