/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: ['firebasestorage.googleapis.com']
  },
  // The party game is its own Vite app in partytable/, built into public/toastparty.
  async rewrites() {
    return [{ source: '/toastparty', destination: '/toastparty/index.html' }];
  },
  // Where the game used to be.
  async redirects() {
    return ['/partytable', '/partytable/index.html'].map((source) => ({ source, destination: '/toastparty', permanent: true }));
  },
  async headers() {
    // Next drops trailing slashes, so the game lives just outside its service worker's folder. The old address still
    // needs its header too, or browsers would refuse the worker that clears the old game away.
    return ['/toastparty', '/partytable'].map((path) => ({
      source: `${path}/sw.js`,
      headers: [{ key: 'Service-Worker-Allowed', value: path }],
    }));
  },
};

export default nextConfig;
