import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  // Served by the portfolio at /partytable, from its public folder.
  base: '/partytable/',
  build: { outDir: '../public/partytable', emptyOutDir: true, chunkSizeWarningLimit: 2000 },
  plugins: [
    VitePWA({
      registerType: 'autoUpdate',
      scope: '/partytable',
      includeAssets: ['icon.svg'],
      workbox: {
        globPatterns: ['**/*.{js,css,html,svg,png,woff2,webp,json}'],
        maximumFileSizeToCacheInBytes: 5_000_000,
      },
      manifest: {
        name: 'Party Table',
        short_name: 'Party Table',
        description: 'Drinking games for one phone in the middle of the table',
        id: '/partytable',
        start_url: '/partytable',
        scope: '/partytable',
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
})
