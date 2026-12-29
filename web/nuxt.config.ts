export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  devtools: { enabled: false },
  routeRules: {
    '/api/**': {
      proxy: `${process.env.API_URL || 'http://127.0.0.1:8000'}/**`
    }
  }
})