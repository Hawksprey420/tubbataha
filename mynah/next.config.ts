import type { NextConfig } from 'next';

const nextConfig: NextConfig = {
  // Enable React strict mode for better development experience
  reactStrictMode: true,

  // Environment variables available to the client
  env: {
    NEXT_PUBLIC_TANDIKAN_API_URL: process.env.NEXT_PUBLIC_TANDIKAN_API_URL || 'http://localhost:8000/api/v1',
  },
};

export default nextConfig;
