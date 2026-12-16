# Prague · Web

The bilingual public website of [Prague](https://github.com/mintovskoy/Prague).
[Русский](https://prague-web.pages.dev/) · [English](https://prague-web.pages.dev/en)

## Run locally

Use Node.js 22.12+ or 24 LTS. In this directory:

```sh
npm ci --ignore-scripts
npm run dev
npm run build
npm run check
npm run preview
```

Publish only `dist/`. To preview without a server, open `dist/index.html` or `dist/en.html` with sibling assets in place. On Windows PowerShell, `npm.cmd` also works. Site publication does not publish a browser release.

## Design and data

- The preview renders real HTML with the Prague logo, dark theme tokens from [browser.css](../ui/browser.css), and placement based on [stage-layout](../stage-layout/) and [stage-rail](../stage-rail/). Only the placement controls are live. The address bar and the other browser controls are contextual, not a browser running inside the webpage.
- The widget lab shares presentation, typography, labels, glyphs and arithmetic/unit routines from [Prague.jsx](../stage-dock/widgets/Prague.jsx) and [Prague.css](../stage-dock/widgets/Prague.css). The web adaptation uses native HTML controls; it doesn't import app stores, read profiles or use privileged APIs. Drafts, focus timer, form state and calculations remain page-local. No background or clipboard delegation, server calls, account, analytics, or storage.
- The protection section uses the native Prague [preferences theme](../ui/preferences.css) with readable disclosures. It describes the browser's [defaults](../docs/PRIVACY.md) but cannot change browser settings. Copy about new profiles refers to the tested preview build, not an installer.
- React and Vite run at build time. Each document contains compiled styles and an isolated standalone script. No React runtime or CSS chunk is needed. Both locale routes remain usable without JS. With JS, the locale control keeps the reader's actual position and state without reloading or inheriting an old hash fragment.
- Keep releases truthful. Do not add links until public artifacts and distribution checks exist.

## Licences

Code and original web design: [MPL 2.0](public/MPL-2.0.txt). Manrope ships locally with Latin and Cyrillic WOFF2 subsets under the [SIL Open Font License](public/Manrope-LICENSE.txt).

[**Vltava in Prague at sunset**](https://commons.wikimedia.org/wiki/File:Vltava_in_Prague_at_sunset.jpg), photographed by [Ввласенко](https://commons.wikimedia.org/wiki/User:%D0%92%D0%B2%D0%BB%D0%B0%D1%81%D0%B5%D0%BD%D0%BA%D0%BE), is licensed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), as are its WebP derivatives. The source photo is 5590 × 2993; [prague-skyline.webp](public/prague-skyline.webp) was converted with light noise reduction from the Commons 3840 × 2056 rendition, without upscaling. Responsive copies (640, 1280 and 1920 pixels wide) are monochrome. CSS crops and darkens the background. This is site photography, not a browser wallpaper. [Published credits](public/prague-photo.html) · [Plain-text notice](public/prague-photo.txt).

## Regression checks

Check both languages, click an anchor then scroll away and switch locale rapidly. Check all four panel positions at desktop and phone sizes. Open settings disclosures with Enter or Space, try all seven widgets, then switch language preserving widget state. Confirm the mobile viewport requests only one appropriate hero image and that the page makes no off-site requests.
