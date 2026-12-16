# Prague · Web

The bilingual public website of [Prague](https://github.com/mintovskoy/Prague).
[Русский](https://prague-web.pages.dev/) · [English](https://prague-web.pages.dev/en)

## Run locally

Use Node.js 22.12+ or 24 LTS. In this directory:

```sh
npm ci --ignore-scripts
npm run dev
```

To build, verify and preview production output:

```sh
npm run build
npm run check
npm run preview
```

Publish only `dist/`. For an offline preview, open `dist/index.html` or `dist/en.html` with all sibling files in place. On Windows PowerShell, `npm.cmd` also works. The site does **not** publish a browser release.

## How it works

- React and Vite run at build time. Each document contains its compiled styles, translations and small standalone script. No React runtime, CSS chunk, remote fonts, analytics or tracking cookies.
- Cloudflare Pages serves `/` and `/en`. Language changes happen in the open document. They preserve the visible reading position, selected tab bar position, open questions and widget selection, not an old URL fragment. In file previews, the original filename stays unchanged.
- Without JavaScript, both localized HTML documents, navigation, radio controls and disclosures work. Opening a capture displays the original image. With JavaScript, the viewer starts at fit and offers a centered 1:1 view.
- `src/copy.mjs` holds RU/EN text pairs. Keep release status accurate. Do not add downloads until the corresponding artifacts and distribution checks exist.

## Provenance

All 24 WebP captures are lossless screenshots or direct crops from **Prague Rail for Windows**, build 20261216163859, in a clean test profile. Both locales show the four native panel positions, the seven local widgets and the tracking protection control. The profile uses the built-in coal background and mint palette. See [widget source](../stage-dock/widgets/Prague.jsx), [widget styles](../stage-dock/widgets/Prague.css), [rail](../stage-rail/) and [privacy notes](../docs/PRIVACY.md). The tests compare every capture against the SHA-256 catalogue in `tests/captures.json`. Update it only from fresh, reviewed and sanitized captures.

The background behind the browser is a photograph of Prague, **not** a browser wallpaper: [Prague skyline view](https://commons.wikimedia.org/wiki/File:Prague_skyline_view.jpg) by MurderousPass, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/), delivered locally as WebP. The Prague logo is supplied by the browser project. The site source uses the [Mozilla Public License 2.0](public/MPL-2.0.txt).

Manrope is bundled locally from the locked Fontsource package. Only Latin and Cyrillic variable WOFF2 subsets ship, under the [SIL Open Font License](public/Manrope-LICENSE.txt).

## Manual regression checks

Check both direct routes, repeat the language switch quickly and use the back/forward buttons. Click Widgets, manually scroll back to the top and change language: the viewport must stay at the top. Choose Left, Top, Right and Bottom, then each widget. Recheck the viewer at 320px, desktop width and reduced motion. Inspect network requests: only same-site static resources should load during normal browsing.
