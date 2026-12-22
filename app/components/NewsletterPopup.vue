<script lang="ts" setup>
const AUTO_OPEN_DELAY_MS = 4000
const route = useRoute()
const { isOpen, closeNewsletter, remember, storedStatus } = useNewsletter()

const dialogRef = ref<HTMLElement | null>(null)
const emailInput = ref<HTMLInputElement | null>(null)
const submitted = ref(false)
const sending = ref(false)
const alreadySubscribed = ref(false)
const feedback = ref({
  status: '' as '' | 'success' | 'error',
  title: '',
  message: '',
})

let autoOpenTimer: ReturnType<typeof setTimeout> | undefined
let previouslyFocused: HTMLElement | null = null

function isHomePath(path: string) {
  return path === '/'
}

function clearAutoOpen() {
  if (autoOpenTimer) {
    clearTimeout(autoOpenTimer)
    autoOpenTimer = undefined
  }
}

function scheduleAutoOpen() {
  clearAutoOpen()
  if (!import.meta.client) return
  if (!isHomePath(route.path)) return
  if (storedStatus()) return
  autoOpenTimer = setTimeout(() => {
    if (!isHomePath(route.path) || storedStatus()) return
    isOpen.value = true
  }, AUTO_OPEN_DELAY_MS)
}

function dismiss() {
  if (!alreadySubscribed.value && feedback.value.status !== 'success') {
    remember('dismissed')
  }
  closeNewsletter()
}

function focusableElements() {
  if (!dialogRef.value) return []
  return [...dialogRef.value.querySelectorAll<HTMLElement>(
    'a[href], button:not([disabled]), input:not([disabled]):not([type="hidden"]), textarea:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])',
  )].filter(el => el.offsetParent !== null || el === document.activeElement)
}

function onKeydown(event: KeyboardEvent) {
  if (!isOpen.value) return
  if (event.key === 'Escape') {
    event.preventDefault()
    dismiss()
    return
  }
  if (event.key !== 'Tab') return

  const items = focusableElements()
  if (!items.length) return
  const first = items[0]
  const last = items[items.length - 1]
  const active = document.activeElement

  if (event.shiftKey && active === first) {
    event.preventDefault()
    last.focus()
  }
  else if (!event.shiftKey && active === last) {
    event.preventDefault()
    first.focus()
  }
}

watch(isOpen, async (open) => {
  if (!import.meta.client) return
  document.body.style.overflow = open ? 'hidden' : ''
  if (open) {
    previouslyFocused = document.activeElement instanceof HTMLElement ? document.activeElement : null
    await nextTick()
    if (alreadySubscribed.value || feedback.value.status === 'success') {
      dialogRef.value?.querySelector<HTMLElement>('.newsletter-close')?.focus()
    }
    else {
      emailInput.value?.focus()
    }
  }
  else {
    previouslyFocused?.focus()
    previouslyFocused = null
  }
})

watch(() => route.path, () => {
  if (isOpen.value) closeNewsletter()
  scheduleAutoOpen()
})

onMounted(() => {
  alreadySubscribed.value = storedStatus() === 'subscribed'
  scheduleAutoOpen()
  window.addEventListener('keydown', onKeydown)
})

onUnmounted(() => {
  clearAutoOpen()
  window.removeEventListener('keydown', onKeydown)
  document.body.style.overflow = ''
})

const handleSubmit = async (event: Event) => {
  event.preventDefault()
  submitted.value = true

  const form = event.target as HTMLFormElement
  if (!form.checkValidity()) {
    form.reportValidity()
    return
  }

  sending.value = true
  feedback.value = { status: '', title: '', message: '' }

  const formData = new FormData(form)
  const urlSearchParams = new URLSearchParams()
  formData.forEach((value, key) => {
    urlSearchParams.append(key, value.toString())
  })

  try {
    const response = await fetch('/', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: urlSearchParams.toString(),
    })

    if (!response.ok) {
      throw new Error(`Request failed with status ${response.status}`)
    }

    remember('subscribed')
    alreadySubscribed.value = true
    feedback.value = {
      status: 'success',
      title: 'You are on the list',
      message: 'Thanks for subscribing. We will send studio news, playtests, and release updates.',
    }
    form.reset()
  }
  catch (error) {
    feedback.value = {
      status: 'error',
      title: 'Something went wrong',
      message: error instanceof Error
        ? error.message
        : 'Please try again later or reach us on Discord.',
    }
  }
  finally {
    sending.value = false
  }
}
</script>

<template>
    <div
      class="newsletter-overlay"
      :class="{ 'is-open': isOpen }"
      :aria-hidden="!isOpen"
      :inert="!isOpen"
    >
      <div class="newsletter-backdrop" @click="dismiss" />
      <div
        ref="dialogRef"
        class="newsletter-dialog"
        role="dialog"
        aria-modal="true"
        aria-labelledby="newsletter-title"
        aria-describedby="newsletter-copy"
      >
        <button
          class="newsletter-close"
          type="button"
          aria-label="Close newsletter signup"
          @click="dismiss"
        >
          <span aria-hidden="true">×</span>
        </button>

        <p class="newsletter-kicker">Newsletter</p>
        <h2 id="newsletter-title">Get studio news</h2>
        <p id="newsletter-copy">
          Leave your email for updates on new games, playtests, and releases.
        </p>

        <div v-if="alreadySubscribed && feedback.status !== 'success'" class="newsletter-feedback">
          <p class="newsletter-note">You are already subscribed from this browser.</p>
          <button class="btn" type="button" @click="dismiss">
            Close
          </button>
        </div>

        <form
          v-show="feedback.status !== 'success' && !alreadySubscribed"
          name="newsletter"
          method="post"
          action="/"
          data-netlify="true"
          netlify-honeypot="bot-field"
          :class="{ submitted }"
          @submit="handleSubmit"
        >
          <input type="hidden" name="form-name" value="newsletter">
          <p class="hidden">
            <label>
              Don’t fill this out if you’re human:
              <input name="bot-field">
            </label>
          </p>
          <label class="newsletter-field">
            <span>Email*</span>
            <input
              ref="emailInput"
              type="email"
              name="email"
              autocomplete="email"
              placeholder="Enter your email"
              required
            >
          </label>
          <div class="newsletter-check">
            <input id="newsletter-privacy" type="checkbox" name="privacy" value="yes" required>
            <label for="newsletter-privacy">
              I've read and accept ForgePlay
              <NuxtLink to="/privacy-policy/">privacy policy</NuxtLink>
            </label>
          </div>
          <div class="newsletter-actions">
            <button class="btn" type="submit" :disabled="sending">
              {{ sending ? 'Sending…' : 'Subscribe' }}
            </button>
            <button class="newsletter-skip" type="button" @click="dismiss">
              No thanks
            </button>
          </div>
        </form>

        <div
          v-if="feedback.status"
          class="newsletter-feedback"
          :class="feedback.status"
          role="status"
        >
          <h3>{{ feedback.title }}</h3>
          <p>{{ feedback.message }}</p>
          <button class="btn" type="button" @click="dismiss">
            Close
          </button>
        </div>
      </div>
    </div>
</template>

<style scoped>
@reference 'assets/css/main.css';

.newsletter-overlay {
  @apply fixed inset-0 z-50 flex items-end sm:items-center justify-center p-4 sm:p-6;
  pointer-events: none;
  visibility: hidden;
}

.newsletter-overlay.is-open {
  pointer-events: auto;
  visibility: visible;
}

.newsletter-backdrop {
  @apply absolute inset-0 bg-black/70;
  opacity: 0;
  transition: opacity 0.25s ease;
}

.newsletter-overlay.is-open .newsletter-backdrop {
  opacity: 1;
}

.newsletter-dialog {
  @apply relative z-10 w-full max-w-lg text-left rounded-2xl p-6 sm:p-10 bg-gradient-to-br from-neutral-700/90 to-neutral-900/90 backdrop-blur-2xl;
  filter: drop-shadow(5px 5px 10px --alpha(var(--color-brown-950) / 70%));
  box-shadow:
    inset 0 -6px 1px --alpha(var(--color-neutral-900) / 50%),
    inset 0 6px 1px --alpha(var(--color-white) / 20%);
  transform: translateY(1.25rem);
  opacity: 0;
  transition: transform 0.25s ease, opacity 0.25s ease;
}

.newsletter-overlay.is-open .newsletter-dialog {
  transform: translateY(0);
  opacity: 1;
}

.newsletter-close {
  @apply absolute top-3 right-3 sm:top-4 sm:right-4 inline-flex items-center justify-center min-w-11 min-h-11 text-3xl leading-none text-foreground hover:text-orange;
}

.newsletter-kicker {
  @apply font-display uppercase text-yellow text-sm tracking-wide mb-2;
}

h2 {
  @apply text-3xl sm:text-4xl mb-3 pr-10;
}

#newsletter-copy,
.newsletter-note {
  @apply text-base sm:text-lg mb-6;
}

.newsletter-field {
  @apply block mb-5;
  span {
    @apply block font-display text-lg mb-2;
  }
  input {
    @apply w-full bg-transparent border-b border-yellow px-1 py-2 text-lg text-foreground placeholder:text-foreground/50;
    &:focus {
      outline: none;
      @apply bg-neutral-900;
    }
  }
  &:has(input:invalid):is(.submitted *) input {
    @apply border-red-700;
  }
}

.newsletter-check {
  @apply flex items-start gap-3 mb-6;
  input {
    @apply mt-1 w-5 h-5 shrink-0;
  }
  label {
    @apply text-sm;
  }
  a {
    @apply underline hover:text-orange;
  }
}

.newsletter-actions {
  @apply flex flex-col sm:flex-row items-center gap-4;
}

.newsletter-skip {
  @apply underline text-sm hover:text-orange min-h-11;
}

.newsletter-feedback {
  @apply mt-2;
  h3 {
    @apply text-2xl mb-2;
  }
  p {
    @apply mb-6;
  }
  &.error h3 {
    @apply text-orange;
  }
}

form.submitted .newsletter-check:has(input:invalid) input {
  @apply outline outline-2 outline-red-700;
}
</style>
