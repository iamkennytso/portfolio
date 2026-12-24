/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: ['firebasestorage.googleapis.com']
  },
  // Toast Party used to be served here. It has its own site and repository now.
  async redirects() {
    return ['/toastparty', '/toastparty/index.html', '/partytable', '/partytable/index.html'].map((source) => ({
      source,
      destination: 'https://toastparty-a2640.web.app',
      permanent: false,
    }));
  },
  async headers() {
    // Phones that saved the game at an old address still ask for its service worker. These clear the old game away, and
    // browsers refuse them without this header, as the game lived just outside their folders.
    return ['/toastparty', '/partytable'].map((path) => ({
      source: `${path}/sw.js`,
      headers: [{ key: 'Service-Worker-Allowed', value: path }],
    }));
  },
};

export default nextConfig;
