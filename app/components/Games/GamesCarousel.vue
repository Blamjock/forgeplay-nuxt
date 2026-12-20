<script lang="ts" setup>
import emblaCarouselVue from 'embla-carousel-vue'
import type { GamesCollectionItem } from '@nuxt/content';
import { watchOnce } from '@vueuse/core';

  const {carousel, gameId} = defineProps<{carousel: GamesCollectionItem['carousel'], gameId: GamesCollectionItem['id'] }>();
  const slideLogo = computed(() => {
    if (gameId === 'last-whisper')
      return `/images/games/${gameId}/icon.jpg`
    if (gameId === 'candy-math-land')
      return `/images/games/${gameId}/logo.png`
    return null
  });
  function showSlideLogo(url: string) {
    if (!slideLogo.value)
      return false
    // The coming-soon banner already has the Candy Math Land logo in the artwork.
    if (gameId === 'candy-math-land' && url === '/banner.jpg')
      return false
    return true
  }
  const selectedIndex = ref<number>(0);
  const root = ref<HTMLElement | null>(null);
  const [emblaMainRef, emblaMainApi] = emblaCarouselVue(carousel?.options);
  const [emblaThumbnailRef, emblaThumbnailApi] = emblaCarouselVue(carousel?.options);

  function slideSrc(url: string) {
    return `/images/games/${gameId}${url}`
  }

  function pauseHiddenVideos() {
    const videos = root.value?.querySelectorAll('video') ?? []
    videos.forEach((video) => {
      const slide = video.closest('.embla__slide')
      const index = slide ? Number((slide as HTMLElement).dataset.index) : -1
      if (index !== selectedIndex.value)
        video.pause()
    })
  }

  function onSelect() {
  if (!emblaMainApi.value || !emblaThumbnailApi.value)
    return
  selectedIndex.value = emblaMainApi.value.selectedScrollSnap()
  emblaThumbnailApi.value.scrollTo(emblaMainApi.value.selectedScrollSnap())
  pauseHiddenVideos()
}

function onThumbClick(index: number) {
  if (!emblaMainApi.value || !emblaThumbnailApi.value)
    return
  emblaMainApi.value.scrollTo(index)
}

watchOnce(emblaMainApi, (emblaMainApi) => {
  if (!emblaMainApi)
    return

  onSelect()
  emblaMainApi.on("select", onSelect)
  emblaMainApi.on("reInit", onSelect)
})
  


</script>

<template>
  <div v-if="carousel?.slides && carousel?.slides?.length > 0" ref="root" class="embla" :class="{'embla__vertical': carousel?.options?.axis === 'y'}">
    <div ref="emblaMainRef" class="embla__viewport">
      <div class="embla__container">
        <div v-for="(slide, index) in carousel?.slides" :key="`slide-${index}`" class="embla__slide" :data-index="index">
          <div class="embla__media">
            <video
              v-if="slide.type === 'video'"
              class="embla__image embla__video"
              :src="slideSrc(slide.url)"
              :poster="slide.poster ? slideSrc(slide.poster) : undefined"
              :aria-label="slide.alt || 'Trailer'"
              controls
              playsinline
              preload="metadata"
            />
            <NuxtImg
              v-else
              :src="`/games/${gameId}${slide.url}`"
              class="embla__image"
              :alt="slide.alt || `Gameplay screenshot ${index + 1}`"
              loading="lazy"
              sizes="100vw md:800px"
            />
            <img
              v-if="showSlideLogo(slide.url)"
              class="embla__logo"
              :class="{ 'embla__logo--mark': gameId === 'candy-math-land' }"
              :src="slideLogo ?? undefined"
              alt=""
            >
          </div>
        </div>
      </div>
    </div>
    <div ref="emblaThumbnailRef" class="embla__thumbnails">
      <div class="embla__container">
        <div 
        v-for="(slide, index) in carousel?.slides" 
        :key="`thumb-${index}`" 
        class="embla__slide" 
        :class="{'is-selected': selectedIndex === index}"
        @click="onThumbClick(index)"
        
        >
          <NuxtImg
            :src="`/games/${gameId}${slide.type === 'video' && slide.poster ? slide.poster : slide.url}`"
            class="embla__image"
            :alt="slide.alt ? `${slide.alt} thumbnail` : `Screenshot ${index + 1} thumbnail`"
            loading="lazy"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<style  scoped>
@reference 'assets/css/main.css';
.embla{
  --vertical-size: 95vh;
  @apply relative overflow-hidden flex flex-col gap-4  max-w-[800px];
  filter: drop-shadow(5px 5px 0.75rem rgba(0, 0, 0, 0.5));
 
  &.embla__vertical {
    @apply flex-row justify-center sm:py-16 py-6;
    @media (width < 1024px) {
    --vertical-size: 80vh;
  }
  @container (width < 50vh) {
    --vertical-size: 75vh;
  }
  }
  
}
.embla__viewport {
  @apply overflow-hidden;
}
.embla__container {
  @apply flex -ml-4;
  
}
.embla__vertical .embla__container {
  @apply flex-col ml-0 -mt-4;
  height: var(--vertical-size);
}
.embla__slide {
  @apply flex-shrink-0 w-full min-w-0 h-full pl-4 basis-full;
  &:is(.embla__vertical .embla__slide) {
    @apply pt-4 pl-0;
  }
}
.embla__thumbnails {
  @apply flex-shrink-0 overflow-hidden max-w-full;
}
.embla__thumbnails .embla__slide {
  @apply opacity-30 min-w-0 transition-opacity duration-300;
  flex-basis: 25%;
  max-width: 25%;
  &:is(.embla__vertical .embla__slide) {
    flex-basis: auto;
    max-width: none;
    max-height: calc(var(--vertical-size) / 4);
  }
  
}
.embla__thumbnails .embla__slide.is-selected {
  @apply opacity-100 ;
  .embla__image {
    @apply border-2 border-orange;
  }
}

.embla__media {
  @apply relative h-full w-full;
}
.embla__logo {
  @apply absolute top-[4%] left-[4%] w-[11%] max-w-16 h-auto rounded-lg border-2 border-white pointer-events-none;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.45);
}
.embla__logo--mark {
  @apply top-[3%] left-[3%] w-[20%] max-w-36 rounded-none border-0;
  box-shadow: none;
  filter: drop-shadow(0 2px 8px rgba(0, 0, 0, 0.55));
}
.embla__image {
  @apply rounded-lg object-contain h-full w-full;
  &:is(.embla__vertical .embla__image) {
    @apply h-full w-auto;
  }
}
.embla__video {
  @apply bg-black aspect-video;
}
</style>
