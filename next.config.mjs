/** @type {import('next').NextConfig} */
const nextConfig = {
  images: {
    domains: ['firebasestorage.googleapis.com']
  },
  // The party game is its own Vite app in partytable/, built into public/partytable.
  async rewrites() {
    return [{ source: '/partytable', destination: '/partytable/index.html' }];
  },
  async headers() {
    return [
      {
        // Next drops trailing slashes, so the game lives just outside its service worker's folder.
        source: '/partytable/sw.js',
        headers: [{ key: 'Service-Worker-Allowed', value: '/partytable' }],
      },
    ];
  },
};

export default nextConfig;
