<script lang="ts" setup>


import type { GamesCollectionItem } from '@nuxt/content';

const props = defineProps<{game:Partial<GamesCollectionItem>}>();
  
const route = useRoute();  
const isGamePage = computed(() => {
  const current = route.path.replace(/\/$/, '')
  const gamePath = props.game.path?.replace(/\/$/, '')
  return Boolean(gamePath && current === gamePath)
})
const gamesStatus = useState<Record<string, IGameStatus>>('gamesStatus', () => shallowRef({}));

if (props.game.game_id && !gamesStatus.value[props.game.game_id]) {    
    const status = useGameStatus(props.game.release_date);
    if (status.value) {
       Object.assign(gamesStatus.value, {
        [props.game.game_id]: status.value
      });
    }
  }
const gameStatus = computed(() =>
  props.game.game_id ? gamesStatus.value[props.game.game_id] : null,
)
const titleLines = computed(() => props.game.title_lines?.filter(Boolean) ?? [])
</script>

<template>
  <div class="hero" :class="{ 'hero--clear': game.hero_bg_sharp }">
    
    <div class="hero-wrapper">
      <NuxtImg
      :src="`/games/${game.game_id}${game.hero_bg}`"
      class="hero-bg full-width"
      :alt="`${game.name} atmosphere background`"
      width="1920"
      height="800"
      loading="eager"
      fetchpriority="high"
      densities="1x"
      />
      <div class="hero-content" :class="{ 'hero-content--lockup': game.compact_title_rest }">
        <NuxtImg
        :src="`/games/${game.game_id}${game.icon}`"
        class="icon"
        :alt="`${game.name} icon`"
        width="80"
        height="80"
        loading="eager"
        />
        <component v-if="game.logo" :is="isGamePage ? 'h1' : 'h2'" class="hero-logo">
          <NuxtImg
            :src="`/games/${game.game_id}${game.logo}`"
            :alt="game.subtitle ? `${game.name} ${game.subtitle}` : game.name"
            width="960"
            fit="inside"
            loading="eager"
            densities="1x"
          />
        </component>
        <component
          v-else
          :is="isGamePage ? 'h1' : 'h2'"
          class="page-title min-w-0 max-w-full"
          :class="titleLines.length ? ['page-title--lockup', { 'page-title--compact-rest': game.compact_title_rest, 'page-title--fit': game.title_fit }] : 'w-min sm:min-w-1/2'"
        >
          <template v-if="titleLines.length">
            <span
              v-for="(line, index) in titleLines"
              :key="line"
              :class="index === 0 ? 'page-title__lead' : 'page-title__rest'"
            >{{ line }}</span>
          </template>
          <template v-else>{{ game.name }}<br v-if="game.subtitle">{{ game.subtitle }}</template>
        </component>
        <p class="hero-meta text-base sm:text-lg mb-10 flex flex-wrap items-center gap-x-2 gap-y-1"><span class="font-display font-medium text-orange uppercase tracking-widest">{{ game.genre }}</span> <span aria-hidden="true">/</span> <span class="text-yellow">{{ gameStatus?.status }}</span> </p>
        <div>
          <NuxtLink v-if="!isGamePage" class="btn btn-ghost" :to="publicPath(game.path)"><span>Discover {{ game.name }}</span></NuxtLink>
        </div>
      </div>
      
    </div>
    <div class="hero-image-wrapper">
      <div class="hero-image">
        <img
        v-if="game.game_id === 'candy-math-land'"
        :src="`/images/games/${game.game_id}${game.hero_image}`"
        class="hero-image"
        :alt="`${game.name} key art`"
        loading="eager"
        fetchpriority="high"
        />
        <NuxtImg
        v-else
        :src="`/games/${game.game_id}${game.hero_image}`"
        class="hero-image"
        :alt="`${game.name} key art`"
        sizes="md:50vw lg:600px"
        loading="eager"
        fetchpriority="high"
        />
      </div>
    </div>
  </div>
</template>

<style scoped>
@reference 'assets/css/main.css';
.hero {
  @apply relative isolate w-full  overflow-hidden pb-[3%] z-2;
  .hero-wrapper {
    @apply relative pt-32 pb-10 lg:h-[80vh] overflow-hidden wrapper-grid;
    &::before {
      @apply absolute inset-0 bg-gradient-to-tr from-yellow-950/90 to-transparent top-0 h-full w-full;
      content: '';
    }
  }
  .hero-bg {
    @apply absolute inset-0 object-cover object-center w-full h-full blur-sm opacity-70;
    z-index: -1;
  }
  &.hero--clear {
    .hero-wrapper::before {
      background: linear-gradient(90deg, rgb(4 4 4 / 70%) 0%, rgb(4 4 4 / 28%) 46%, transparent 70%);
    }
    .hero-bg {
      @apply blur-none opacity-100;
    }
  }
  .hero-image {
    @apply h-full w-1/2 ml-auto relative;

    z-index: 5;
    img{
      @apply object-contain object-bottom-right w-full h-auto absolute bottom-0 translate-y-[5%] max-h-full;
    }
  }
  /* Keep key art off narrow tablets so titles (e.g. Folklory) are not clipped */
  .hero-image-wrapper {
    @apply absolute inset-0 max-lg:hidden wrapper-grid items-end justify-end pointer-events-none pb-[2.75%];
  }
  .icon {
    @apply border-2 border-foreground rounded-xl;
  }
  .hero-logo {
    @apply m-0 w-full max-w-[34rem];
    :deep(img) {
      @apply block h-auto w-full max-w-full;
    }
  }
  .hero-content {
    @apply h-full flex flex-col justify-center gap-4 relative min-w-0 max-w-full z-10 lg:max-w-[58%] xl:max-w-[52%];
    filter: drop-shadow(2px 2px 10px rgba(0, 0, 0, 0.5));
  }
  .hero-content--lockup {
    @apply gap-2;
    .hero-meta {
      @apply mb-4;
    }
  }
  .page-title--lockup {
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    width: auto;
    max-width: 100%;
  }
  .page-title__lead {
    color: var(--color-foreground);
  }
  .page-title__rest {
    color: transparent;
    white-space: nowrap;
  }
  .page-title--compact-rest .page-title__rest {
    font-size: 0.75em;
  }
  @media (min-width: 1024px) {
    .page-title--fit .page-title__rest {
      font-size: clamp(4rem, 5.6vw, 4.6rem);
    }
  }
  .hero-meta {
    @apply min-w-0 max-w-full;
  }
  & + * {
    @apply -mt-[3%];
  }
}
</style>
