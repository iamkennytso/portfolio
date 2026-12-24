import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'

// `--mode firebase` builds it for its own site, at the root, instead of for the portfolio.
export default defineConfig(({ mode }) => {
  const own = mode === 'firebase'
  const home = own ? '/' : '/toastparty'
  return {
    // Served by the portfolio at /toastparty, from its public folder.
    base: own ? '/' : '/toastparty/',
    build: { outDir: own ? 'dist' : '../public/toastparty', emptyOutDir: true, chunkSizeWarningLimit: 2000 },
    plugins: [
      VitePWA({
        registerType: 'autoUpdate',
        scope: home,
        workbox: {
          globPatterns: ['**/*.{js,css,html,svg,png,woff2,webp,json}'],
          maximumFileSizeToCacheInBytes: 5_000_000,
        },
        manifest: {
          name: 'Toast Party',
          short_name: 'Toast Party',
          description: 'Party games for one phone in the middle of the table',
          id: home,
          start_url: home,
          scope: home,
          display: 'fullscreen',
          orientation: 'any',
          background_color: '#1c0f0a',
          theme_color: '#1c0f0a',
          icons: [
            { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
            { src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
            { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' },
          ],
        },
      }),
    ],
  }
})
