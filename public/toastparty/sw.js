// The game used to live here, and saved itself on people's phones. This takes the place of its service worker, clears
// away what it saved, and sends any open page to the new address.
self.addEventListener('install', () => self.skipWaiting())
self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    for (const key of await caches.keys()) if (key.endsWith('/toastparty')) await caches.delete(key)
    const pages = await self.clients.matchAll({ type: 'window' })
    await self.registration.unregister()
    await Promise.all(pages.map((page) => page.navigate('/toastparty').catch(() => {})))
  })())
})
