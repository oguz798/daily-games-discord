import { defineConfig, loadEnv } from 'vite'

// https://vite.dev/config/
export default defineConfig(({ mode }) => {
  const { DEV_TUNNEL_HOST } = loadEnv(mode, process.cwd(), '')

  return {
    server: {
      allowedHosts: DEV_TUNNEL_HOST ? [DEV_TUNNEL_HOST] : [],
      proxy: {
        '/api': 'http://127.0.0.1:8000',
        '/health': 'http://127.0.0.1:8000',
      },
    },
    devtools: {
      // Remove this `apply` property to enable devtools for build as well
      apply: 'serve',
    },
  }
})