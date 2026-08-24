<script lang="ts" setup>
import emblaCarouselVue from 'embla-carousel-vue'
import type { GamesCollectionItem } from '@nuxt/content'
import { watchOnce } from '@vueuse/core'

type CarouselSlide = NonNullable<NonNullable<GamesCollectionItem['carousel']>['slides']>[number]

const props = defineProps<{
  carousel: GamesCollectionItem['carousel']
  gameId: string
}>()

const selectedIndex = ref(0)
const mainVideoRefs = ref<HTMLVideoElement[]>([])

const slides = computed(() => {
  const list = [...(props.carousel?.slides ?? [])]
  return list.sort((a, b) => {
    const aVideo = a.type === 'video' ? 0 : 1
    const bVideo = b.type === 'video' ? 0 : 1
    return aVideo - bVideo
  })
})

const [emblaMainRef, emblaMainApi] = emblaCarouselVue(props.carousel?.options)
const [emblaThumbnailRef, emblaThumbnailApi] = emblaCarouselVue(props.carousel?.options)

function isVideo(slide: CarouselSlide) {
  return slide.type === 'video'
}

function imageSrc(url: string) {
  return gameAssetSrc(props.gameId, url)
}

function videoSrc(url: string) {
  return gameVideoSrc(props.gameId, url)
}

function setMainVideoRef(el: unknown, index: number) {
  if (el instanceof HTMLVideoElement) {
    mainVideoRefs.value[index] = el
  }
}

function pauseInactiveVideos(activeIndex: number) {
  for (const [index, video] of mainVideoRefs.value.entries()) {
    if (!video) continue
    if (index !== activeIndex) {
      video.pause()
    }
  }
}

function onSelect() {
  if (!emblaMainApi.value || !emblaThumbnailApi.value) return
  selectedIndex.value = emblaMainApi.value.selectedScrollSnap()
  emblaThumbnailApi.value.scrollTo(emblaMainApi.value.selectedScrollSnap())
  pauseInactiveVideos(selectedIndex.value)
}

function onThumbClick(index: number) {
  if (!emblaMainApi.value || !emblaThumbnailApi.value) return
  emblaMainApi.value.scrollTo(index)
}

watchOnce(emblaMainApi, (api) => {
  if (!api) return
  onSelect()
  api.on('select', onSelect)
  api.on('reInit', onSelect)
})

watch(selectedIndex, (index) => {
  pauseInactiveVideos(index)
})
</script>

<template>
  <div
    v-if="slides.length > 0"
    class="embla"
    :class="{ embla__vertical: carousel?.options?.axis === 'y' }"
  >
    <div ref="emblaMainRef" class="embla__viewport">
      <div class="embla__container">
        <div
          v-for="(slide, index) in slides"
          :key="`slide-${slide.type}-${slide.url}`"
          class="embla__slide"
        >
          <video
            v-if="isVideo(slide) && videoSrc(slide.url)"
            :ref="(el) => setMainVideoRef(el, index)"
            :src="videoSrc(slide.url)"
            class="embla__image"
            controls
            playsinline
            preload="metadata"
            :aria-label="slide.alt || 'Trailer'"
          />
          <NuxtImg
            v-else-if="imageSrc(slide.url)"
            :src="imageSrc(slide.url)"
            class="embla__image"
            :alt="slide.alt"
          />
        </div>
      </div>
    </div>
    <div ref="emblaThumbnailRef" class="embla__thumbnails">
      <div class="embla__container">
        <div
          v-for="(slide, index) in slides"
          :key="`thumb-${slide.type}-${slide.url}`"
          class="embla__slide"
          :class="{ 'is-selected': selectedIndex === index }"
          @click="onThumbClick(index)"
        >
          <div v-if="isVideo(slide) && videoSrc(slide.url)" class="embla__thumb-video">
            <video
              :src="videoSrc(slide.url)"
              class="embla__image"
              muted
              playsinline
              preload="metadata"
              :aria-label="slide.alt || 'Trailer preview'"
            />
            <span class="embla__play-badge" aria-hidden="true">
              <Icon name="pixelarticons:play" class="size-5" />
            </span>
          </div>
          <NuxtImg
            v-else-if="imageSrc(slide.url)"
            :src="imageSrc(slide.url)"
            class="embla__image"
            :alt="slide.alt"
          />
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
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
  @apply flex-shrink-0;
}
.embla__thumbnails .embla__slide {
  @apply opacity-30 min-w-0 transition-opacity duration-300 cursor-pointer;
  flex-basis: 25%;
  &:is(.embla__vertical .embla__slide) {
    flex-basis: auto;
    max-height: calc(var(--vertical-size) / 4);
  }
  
}
.embla__thumbnails .embla__slide.is-selected {
  @apply opacity-100 ;
  .embla__image {
    @apply border-2 border-orange;
  }
}

.embla__image {
  @apply rounded-lg object-contain h-full w-full;
  &:is(.embla__vertical .embla__image) {
    @apply h-full w-auto;
  }
}

.embla__thumb-video {
  @apply relative h-full w-full;
}

.embla__play-badge {
  @apply absolute inset-0 m-auto flex size-10 items-center justify-center rounded-full bg-background/70 text-orange pointer-events-none;
}
</style>
