export default defineNuxtConfig({
  compatibilityDate: '2026-12-01',
  devtools: { enabled: false },
  css: [
    '@fontsource-variable/anek-latin',
    '@fontsource-variable/anek-devanagari',
    '~/assets/main.css'
  ],
  app: {
    head: {
      title: 'Satark: check a suspicious message',
      htmlAttrs: { lang: 'en' },
      meta: [
        { name: 'description', content: 'Paste a suspicious SMS or WhatsApp message in English, Hindi, Marathi or Hinglish and see what to do next.' }
      ]
    }
  },
  routeRules: {
    '/api/**': {
      proxy: `${process.env.API_URL || 'http://127.0.0.1:8000'}/**`
    }
  }
})
