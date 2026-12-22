const STORAGE_KEY = 'forgeplay-newsletter'

export type NewsletterMemory = 'dismissed' | 'subscribed'

export function useNewsletter() {
  const isOpen = useState('newsletter-open', () => false)

  function openNewsletter() {
    isOpen.value = true
  }

  function closeNewsletter() {
    isOpen.value = false
  }

  function remember(status: NewsletterMemory) {
    if (!import.meta.client) return
    localStorage.setItem(STORAGE_KEY, status)
  }

  function storedStatus(): NewsletterMemory | null {
    if (!import.meta.client) return null
    const value = localStorage.getItem(STORAGE_KEY)
    return value === 'dismissed' || value === 'subscribed' ? value : null
  }

  return {
    isOpen,
    openNewsletter,
    closeNewsletter,
    remember,
    storedStatus,
  }
}
