<script setup>
const MAX = 2000

const samples = [
  { label: 'Bank KYC', text: 'Your SBI account is blocked. Update KYC now at http://sbi-kyc.example.com' },
  { label: 'Lottery', text: 'Congratulations! You have won a lottery prize of Rs 25,00,000. Pay Rs 999 fee to claim. Call 9000000000' },
  { label: 'बिजली बिल', text: 'आपका बिजली कनेक्शन आज रात काट दिया जाएगा। तुरंत 9000000000 पर कॉल करें।' },
  { label: 'Normal message', text: 'Aai, I will reach home by 8. Keep dinner for me.' }
]

const headings = {
  High: 'Do not reply or pay yet.',
  Medium: 'Check this before you act.',
  Low: 'This is not proof that it is safe.'
}

const text = ref('')
const checked = ref('')
const result = ref(null)
const error = ref('')
const loading = ref(false)
const slow = ref(false)
const resultBox = ref(null)

// the free server sleeps when idle, so wake it as soon as the page opens
onMounted(() => { $fetch('/api/health').catch(() => {}) })

function useSample(sample) {
  text.value = sample.text
  result.value = null
  error.value = ''
}

async function checkMessage() {
  if (loading.value || !text.value.trim()) return
  error.value = ''
  result.value = null
  loading.value = true
  const timer = setTimeout(() => { slow.value = true }, 4000)
  try {
    const sent = text.value
    result.value = await $fetch('/api/v1/check', { method: 'POST', body: { text: sent } })
    checked.value = sent
    await nextTick()
    resultBox.value?.focus({ preventScroll: true })
    resultBox.value?.scrollIntoView({ block: 'start' })
  } catch {
    error.value = 'The check did not go through. Wait a few seconds, then press Check message again.'
  } finally {
    clearTimeout(timer)
    slow.value = false
    loading.value = false
  }
}

const escape = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

// split the message into plain and marked pieces, so risky parts stand out
const pieces = computed(() => {
  if (!result.value) return []
  if (result.value.confidence === 'Low') return [{ text: checked.value, mark: false }]

  const sentence = result.value.explanation.match(/Warning words in this message: (.*?)\./)
  const words = sentence ? [...sentence[1].matchAll(/"([^"]+)"/g)].map(m => m[1]) : []

  const patterns = [
    'https?://\\S+', 'www\\.\\S+',
    '[\\w.-]+@[a-z]+', '(?:\\+91[\\s-]?)?[6-9]\\d{4}[\\s-]?\\d{5}', '\\bOTP\\b',
    ...words.map(w => /^[\x00-\x7F]+$/.test(w) ? `\\b${escape(w)}\\b` : escape(w))
  ]
  const finder = new RegExp(`(${patterns.join('|')})`, 'gi')

  // with one capture group, split() puts the matches at the odd positions
  return checked.value.split(finder).map((part, i) => ({ text: part, mark: i % 2 === 1 }))
})

const scamType = computed(() => {
  const type = result.value?.scam_type
  if (!type) return ''
  if (type.startsWith('not sure')) return 'We are not sure which kind of scam this is.'
  const names = {
    kyc_bank_update: 'bank or KYC update',
    courier_customs: 'courier or customs',
    digital_arrest: 'digital arrest',
    electricity_bill: 'electricity bill',
    job_task: 'job or online task',
    loan_app: 'loan app',
    prize_lottery: 'prize or lottery'
  }
  return `Looks like a ${names[type] || type.replaceAll('_', ' ')} scam.`
})
</script>

<template>
  <div class="page">
    <header>
      <p class="brand">Satark <span lang="hi">सतर्क</span></p>
      <a href="https://github.com/Aaditya-Kakad-GIT/satark">Source code</a>
    </header>

    <main>
      <h1>Got a strange message? Check it before you tap.</h1>
      <p class="intro">Works with English, Hindi, Marathi and Hinglish.</p>

      <form class="composer" @submit.prevent="checkMessage">
        <label for="message">Message</label>
        <textarea
          id="message"
          v-model="text"
          rows="5"
          :maxlength="MAX"
          placeholder="Paste the SMS or WhatsApp message here"
          @keydown.ctrl.enter="checkMessage"
          @keydown.meta.enter="checkMessage"
        />
        <div class="actions">
          <span class="count">{{ text.length }} of {{ MAX }}</span>
          <button type="submit" :disabled="loading || !text.trim()">
            {{ loading ? 'Checking…' : 'Check message' }}
          </button>
        </div>
      </form>

      <div class="samples">
        <span>Try an example:</span>
        <button v-for="s in samples" :key="s.label" type="button" @click="useSample(s)">{{ s.label }}</button>
      </div>

      <p v-if="slow" class="note" role="status">The free server is waking up. The first check can take about a minute.</p>
      <p v-if="error" class="note" role="alert">{{ error }}</p>

      <section v-if="result" ref="resultBox" tabindex="-1" class="result" :class="result.confidence" aria-live="polite">
        <div class="verdict">
          <h2>{{ result.verdict }}</h2>
          <p>{{ headings[result.confidence] }}</p>
        </div>

        <div class="body">
          <p class="bubble"><template v-for="(p, i) in pieces" :key="i"><mark v-if="p.mark">{{ p.text }}</mark><template v-else>{{ p.text }}</template></template></p>

          <p v-if="scamType" class="type">{{ scamType }}</p>
          <p>{{ result.explanation }}</p>

          <h3>What to do next</h3>
          <ol>
            <li v-for="step in result.next_steps" :key="step">{{ step }}</li>
          </ol>

          <a v-if="result.confidence !== 'Low'" class="call" href="tel:1930">Call 1930, the cyber crime helpline</a>
          <p class="disclaimer">{{ result.disclaimer }}</p>
        </div>
      </section>
    </main>

    <footer>
      <p>Satark does not save your message. It can be wrong, so never share an OTP, PIN or password with anyone.</p>
    </footer>
  </div>
</template>
