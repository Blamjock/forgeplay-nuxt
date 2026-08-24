<script lang="ts" setup>
const { page } = await useContentPage()
useHead({
  title: () => page.value?.title,
})
</script>

<template>
  <main id="main" class="games-page">
    <ContentRenderer v-if="page" :value="page" class="renderer-wrapper" />
    <section class="relative">
      <BaseGridBg />
      <AboutStats />
      <HomeCardGrid />
    </section>
    <JobsSection />
  </main>
</template>

<style scoped></style>
