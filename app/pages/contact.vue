<script lang="ts" setup>
const { page, pending } = await useContentPage()
useHead({
  title: () => page.value?.title,
})
</script>

<template>
  <main id="main" class="about-page">
    <ContentRenderer v-if="page" :value="page" class="renderer-wrapper" />

    <section v-else-if="!pending">
      <div class="empty-page flex flex-col items-center justify-center h-screen gap-8">
        <h1 class="page-title">Page Not Found</h1>
        <p class="text-xl">Oops! The content you're looking for doesn't exist.</p>
        <NuxtLink to="/" class="btn">Go back home</NuxtLink>
      </div>
    </section>
    <HomeMarquee />
    <BaseContactForm />
  </main>
</template>

<style lang="postcss" scoped>
</style>
