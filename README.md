# MedSyn design

One password-protected page that shows the MedSyn design: design system, web screens, and marketing.

## Run and build

| What | Command |
|---|---|
| Install | `npm install` |
| Work on it locally | `npm run dev` |
| Build | `npm run build` (output in `dist/`) |

## Password

The built page is encrypted with one shared password (AES-256-GCM, key derived with PBKDF2), the same approach as StatiCrypt.
`scripts/encrypt.mjs` reads the password from the `HUB_PASSWORD` environment variable at build time.
Set it in the hosting project's environment variables. Never commit it.
If `HUB_PASSWORD` is not set, a production build on Vercel fails on purpose, so the public link is never published without a password. Local and preview builds are left unprotected and print a warning.

Screenshots in `public/screens/` are plain image files. Only the page is encrypted.

## Where the content comes from

| Part | Source | How it is produced |
|---|---|---|
| Web screens (`public/screens/`, `src/data/screens.json`) | The Vue reference build of the doctor app, sample-data mode | `scripts/capture.py` takes the screenshots, `scripts/build_screens.py` converts them to WebP and writes the list |
| Mobile screens (`public/mobile/`, `src/data/mobile-screens.json`) | The mobile app Figma file, exported from Figma as PNG at 2x | `scripts/build_mobile.py` converts the export zips to WebP and writes the list |
| Design system and sample website (`src/embedded/`) | `source/design-system.html` and `source/medsyn-logo.svg` | `scripts/build_docs.py` |
| Recommended marketing pages | `src/data/marketing-pages.json` | Edited by hand |

Tokens are in `source/tokens/`. Values in the hub come from there.

The live page is https://medsyn-design.vercel.app. Pushes to `main` publish it.
