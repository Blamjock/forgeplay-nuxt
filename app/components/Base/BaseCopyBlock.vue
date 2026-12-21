<script lang="ts" setup>
withDefaults(defineProps<{
  kicker?: string;
  title?: string;
  ctaLabel?: string;
  ctaUrl?: string;
  /** Keep title + body full-width (e.g. game list cards on mobile). */
  stacked?: boolean;
}>(), {
  stacked: false,
})
</script>

<template>
  <div class="copy-block @container/block" :class="{ 'copy-block--stacked': stacked }">
    <header class="copy-block__header">
      <p class="kicker">{{ kicker }}</p>
      <h2 class="section-title">{{ title }}</h2>
    </header>
    <div class="copy-block__body mt-6 sm:mt-10 min-w-0">
      <slot />
      <NuxtLink v-if="ctaUrl" class="btn max-w-full" :to="publicPath(ctaUrl)">
        <span class="truncate">{{ ctaLabel }}</span>
      </NuxtLink>
    </div>
  </div>
</template>

<style scoped>
@reference 'assets/css/main.css';
/* Split only on wide containers — @2xl (~672px) made highlight titles clip on tablets */
.copy-block:not(.copy-block--stacked) {
  .copy-block__header {
    @apply @4xl/block:w-1/2;
  }
  .copy-block__body {
    @apply @4xl/block:w-1/2 @4xl/block:ml-auto;
  }
}

.copy-block--stacked {
  @apply w-full min-w-0;
  .copy-block__header,
  .copy-block__body {
    @apply w-full max-w-full ml-0;
  }
}
</style>
