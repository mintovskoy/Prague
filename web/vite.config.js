// SPDX-License-Identifier: MPL-2.0
import { resolve } from 'node:path'
import { createServer, defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Match the deployed clean English route in both local HTTP servers.
function englishRoute(server) {
  server.middlewares.use((req, _res, next) => {
    if (/^\/en\/?(?:\?|$)/.test(req.url)) req.url = req.url.replace(/^\/en\/?/, '/en.html')
    next()
  })
}

// React authors the page, but its runtime never ships to visitors. Render both
// documents *before* Vite processes HTML so it can rebase the local assets.
function pages() {
  let dev
  return {
    name: 'prague:static-documents',
    configureServer(server) { dev = server; englishRoute(server) },
    configurePreviewServer: englishRoute,
    handleHotUpdate({ file, server }) {
      if (/\.(jsx|mjs)$/.test(file)) {
        server.ws.send({ type: 'full-reload' })
        return []
      }
    },
    transformIndexHtml: {
      order: 'pre',
      async handler(template, context) {
        const server = dev || await createServer({
          appType: 'custom',
          configFile: false,
          plugins: [react()],
          server: { middlewareMode: true, hmr: false, ws: false, watch: null },
        })
        try {
          const { render } = await server.ssrLoadModule('/src/page.jsx')
          return template.replace('<!--prague-->', () =>
            render(context.filename.endsWith('en.html') ? 'en' : 'ru'))
        } finally {
          if (!dev) await server.close()
        }
      },
    },
  }
}

// Inline the small, compiled CSS + JS after Vite's URL transformation.
// A successful HTML request now guarantees layout and locale switching,
// even on a flaky connection. No React, hydration, or CSS chunk at runtime.
function portablePreview() {
  return {
    name: 'prague:portable-preview',
    apply: 'build',
    generateBundle: {
      order: 'post',
      handler(_, bundle) {
        const outputs = Object.values(bundle)
        const html = outputs.filter(x => x.fileName.endsWith('.html'))
        const css = outputs.filter(x => x.fileName.endsWith('.css'))
        const js = outputs.filter(x => x.type === 'chunk')
        if (html.length !== 2 || css.length !== 1 || js.length !== 1 ||
            js[0].imports.length || js[0].dynamicImports.length || js[0].exports.length) {
          throw new Error('Expected 2 localized pages, one stylesheet and one standalone script')
        }
        const styles = String(css[0].source).replace(/url\((['"]?)\.\//g, 'url($1./assets/')
        // The module is shipped as a classic inline script. Preserve module
        // strictness and lexical scope (in particular block-level functions).
        const script = '(()=>{"use strict";' + js[0].code + '\n})();'
        if (/<\/style/i.test(styles) || /<\/script/i.test(script)) throw new Error('Invalid inline asset')
        for (const page of html) {
          let source = String(page.source)
          const match = source.match(/<script type="module"[^>]*><\/script>/)
          const link = source.match(/<link rel="stylesheet"[^>]*>/)
          if (!match?.[0].includes(js[0].fileName) || !link?.[0].includes(css[0].fileName)) {
            throw new Error('Unexpected Vite document structure: ' + page.fileName)
          }
          source = source.replace(link[0], () => '<style>' + styles + '</style>')
          source = source.replace(match[0], '').replace('</body>', () => '<script>' + script + '</script></body>')
          page.source = source
        }
        delete bundle[css[0].fileName]
        delete bundle[js[0].fileName]
      },
    },
  }
}

export default defineConfig({
  base: './',
  plugins: [react(), pages(), portablePreview()],
  build: {
    target: 'es2020',
    modulePreload: false,
    rolldownOptions: {
      input: {
        ru: resolve(import.meta.dirname, 'index.html'),
        en: resolve(import.meta.dirname, 'en.html'),
      },
    },
  },
})
