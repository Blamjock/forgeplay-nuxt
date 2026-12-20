<script lang="ts" setup>
import emblaCarouselVue from 'embla-carousel-vue'
import Autoplay from 'embla-carousel-autoplay'
  const [emblaRef, emblaApi] = emblaCarouselVue({ loop: true, inViewThreshold: 0.5}, [Autoplay()]);

  const slidesInView = ref<number[]>([]);
  onMounted(() => {
    if (emblaApi.value) {
      emblaApi.value.on('slidesInView', () => {
        slidesInView.value = emblaApi?.value?.slidesInView() || [];
      });
      slidesInView.value = emblaApi.value.slidesInView() || [];
    }
  })
  const slides = computed(() => {
    return emblaApi.value ? emblaApi.value.slideNodes() : [];
  });
  
const { data } = await useAsyncData('hero_games', async () => {
  const games = await queryCollection('games')
    .select('title', 'path', 'game_id', 'hero_image', 'hero_bg', 'icon', 'logo', 'name', 'subtitle', 'title_lines', 'compact_title_rest', 'title_fit', 'genre', 'release_date')
    .all()
  const order = ['laser-chickens', 'last-whisper', 'tutam', 'shattered-iron']
  const byId = new Map(games.map(game => [game.game_id, game]))
  return order.flatMap(id => {
    const game = byId.get(id)
    return game ? [game] : []
  })
});

</script>

<template>
  <div v-if="data" ref="emblaRef" class="embla">
    <div class="embla__container">
      <div v-for="game in data" :key="`hero-${game.game_id}`" class="embla__slide">
        <GamesHero :game="game" />
      </div>
    </div>
    <div class="embla__controls wrapper-grid">
      
      <div class="embla__buttons">
        <button 
          v-for="(slide, index) in slides" 
          :key="`dot-${index}`" 
          class="embla__dot" 
          :class="{'in-view': slidesInView.includes(index)}" 
          :aria-label="`Go to slide ${index + 1}`" 
          @click="emblaApi?.scrollTo(index)"
          />
      </div>
    </div>
  </div>
</template>

<style  scoped>
.embla {
    overflow: hidden;
    position: relative;
  }
  .embla__container {
    display: flex;
  }
  .embla__slide {
    flex: 0 0 100%;
    min-width: 0;
  }
  .embla__controls {
    position: absolute;
    bottom: calc(3vw + 2rem);
    left: 0;
    z-index: 10;
  }
  .embla__buttons {
    
    display: flex;
    gap: 0.5rem;
  }
  .embla__dot {
      /* Visual size kept small; padding expands tap target to ~44px */
      width: 0.75rem;
      height: 0.75rem;
      padding: 1rem;
      margin: -1rem;
      box-sizing: content-box;
      background-clip: content-box;
      border-radius: 100vw;
      background-color: var(--color-foreground);
      transition: all 0.3s ease;
      cursor: pointer;
      display: block;
    &.in-view {
      background-color: var(--color-yellow);
      width: 2.25rem;
    }
  }
</style>