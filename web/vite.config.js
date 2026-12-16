// SPDX-License-Identifier: MPL-2.0
import { resolve } from 'node:path'
import { createServer, defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// React authors the page, but its runtime never ships to visitors. Render both
// documents *before* Vite processes HTML so it can rebase the local assets.
function pages() {
  let dev
  return {
    name: 'prague:static-documents',
    configureServer(server) { dev = server },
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

// A portable preview can be opened directly on Windows. Enforce the single
// dependency-free classic script contract before removing module CORS mode;
// web deployment still serves ordinary cacheable, hashed files.
function portablePreview() {
  return {
    name: 'prague:portable-preview',
    apply: 'build',
    transformIndexHtml: {
      order: 'post',
      handler(html, { bundle }) {
        const chunks = Object.values(bundle).filter(item =>
          item.type === 'chunk' && html.includes(item.fileName))
        if (chunks.length !== 1 || chunks[0].imports.length ||
            chunks[0].dynamicImports.length || chunks[0].exports.length) {
          throw new Error('The portable preview requires one standalone enhancement script')
        }
        return html.replace('<script type="module" crossorigin ', '<script defer ')
          .replace('<link rel="stylesheet" crossorigin ', '<link rel="stylesheet" ')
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
