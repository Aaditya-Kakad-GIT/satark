<script setup>
const text = ref('')
const result = ref(null)
const error = ref('')
const loading = ref(false)

async function checkMessage() {
  error.value = ''
  result.value = null
  loading.value = true
  try {
    result.value = await $fetch('/api/v1/check', {
      method: 'POST',
      body: { text: text.value }
    })
  } catch {
    error.value = 'Could not check the message. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main>
    <h1>Satark</h1>
    <p>Paste a suspicious message to check it.</p>

    <textarea v-model="text" rows="6" maxlength="2000" placeholder="Paste the message here" />
    <button :disabled="loading || !text.trim()" @click="checkMessage">
      {{ loading ? 'Checking...' : 'Check message' }}
    </button>

    <p v-if="error">{{ error }}</p>

    <section v-if="result" :class="result.confidence">
      <h2>{{ result.verdict }}</h2>
      <p>Confidence: {{ result.confidence }}</p>
      <p v-if="result.scam_type">Type: {{ result.scam_type.replaceAll('_', ' ') }}</p>
      <p>{{ result.explanation }}</p>
      <h3>What to do next</h3>
      <ul>
        <li v-for="step in result.next_steps" :key="step">{{ step }}</li>
      </ul>
      <small>{{ result.disclaimer }}</small>
    </section>
  </main>
</template>

<style>
body { font-family: system-ui, sans-serif; margin: 0; padding: 16px; }
main { max-width: 600px; margin: auto; }
textarea { width: 100%; box-sizing: border-box; padding: 10px; font: inherit; }
button { margin-top: 8px; padding: 10px 16px; font: inherit; cursor: pointer; }
section { margin-top: 16px; padding: 16px; border-left: 6px solid gray; background: #f4f4f4; }
section.High { border-color: #c62828; }
section.Medium { border-color: #ef8f00; }
</style>