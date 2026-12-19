<script lang="ts" setup>
const route = useRoute();
const { data } = await useAsyncData(route.path, () => {
  return queryCollection('games').path(route.path).first();
});

const game = computed(() => data.value)
const breadcrumbLabel = useState<string | null>('breadcrumb-current-label', () => null)
breadcrumbLabel.value = game.value?.name ?? null
watchEffect(() => {
  breadcrumbLabel.value = game.value?.name ?? null
})
onUnmounted(() => {
  breadcrumbLabel.value = null
})
const title = computed(() => game.value?.name || game.value?.title || 'Game')
const description = computed(() =>
  game.value?.description
  || `${title.value} by ForgePlay Studio — discover gameplay, platforms, and details.`
)
const ogImage = computed(() => {
  if (!game.value?.game_id) return undefined
  const cover = game.value.cover_image || game.value.hero_image
  return cover ? `/images/games/${game.value.game_id}${cover}` : undefined
})

usePageSeo({
  title: title.value,
  description: description.value,
  image: ogImage.value,
})

if (game.value) {
  useSchemaOrg([
    defineWebPage({
      name: title.value,
      description: description.value,
    }),
    defineSoftwareApp({
      '@type': 'VideoGame',
      name: title.value,
      description: description.value,
      image: ogImage.value,
      applicationCategory: 'GameApplication',
      genre: game.value.genre,
      operatingSystem: game.value.platforms?.map(p => p.platform_name || p.platform_id).join(', ') || undefined,
      author: {
        '@type': 'Organization',
        name: 'ForgePlay Studio',
        url: 'https://forgeplay.studio',
      },
    }),
  ])
}
</script>

<template>
  <main v-if="data" id="main" class="game-page">
    
    <GamesHero :game="data" />
    <section class="page-content relative">
      <SvgNoiseBg />
      <div class="flex flex-col lg:flex-row gap-6 justify-between">
        <aside class="sidebar"><GamesSpec :game="data" />
        
        </aside>
        <div class="lg:order-1 pb-20">
          
          <ContentRenderer v-if="data" class="prose-forgeplay xl:text-lg" :value="data" />

            <div class="bg-neutral-700/20 p-2 -mx-4 sm:p-4 rounded-xl mt-20 @container">
              <GamesCarousel v-if="data.carousel" :carousel="data.carousel" :game-id="data.game_id" />
            </div>
          
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
@reference 'assets/css/main.css';
.page-content{
  @apply isolate;
  background-image: radial-gradient(circle 30vw at 85% 30%, --alpha(var(--color-orange) / 50%), transparent);
  
}
.sidebar {
  @apply lg:order-2 shrink-0 pb-20;
}
</style>
