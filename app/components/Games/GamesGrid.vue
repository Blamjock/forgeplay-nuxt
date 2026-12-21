<script lang="ts" setup>
const { data } = await useAsyncData('games-list', () => {
  return queryCollection('games').select('title', 'path', 'game_id', 'cover_image','release_date','name', 'description').all();
});
const gamesFilters = [
  { text: 'All Games', value: 'all' },
  { text: 'Released', value: 'released' },
  { text: 'Work in Progress', value: 'in_progress' },
  { text: 'Concept', value: 'concept' }
]
const currentFilter = ref(gamesFilters[0]?.value)
const gamesStatus = useState<Record<string, IGameStatus>>('gamesStatus', () => shallowRef({}));
if (data.value) {
  for (const game of data.value) {
    if (!game.release_date && gamesStatus.value[game.game_id]) continue;
    const status = useGameStatus(game.release_date);
    if (status.value) {
       Object.assign(gamesStatus.value, {
        [game.game_id]: status.value
      });
    }
  }
}
</script>

<template>
  <section class="mb-16">
    <ul class="flex gap-4 mb-8 flex-wrap justify-center">
      <li v-for="filter in gamesFilters" :key="filter.value">
        <button 
        class="filter-button"
        :class="{ 'active': currentFilter === filter.value }"
        @click="currentFilter = filter.value">
        {{ filter.text }}
      </button>
      </li>
      
    </ul>
  
  <div class="grid grid-cols-1 gap-10 xl:gap-16">
    
      <div v-for="game in data" v-show="gamesStatus[game.game_id]?.status_id === currentFilter || currentFilter === 'all'" :key="game.game_id" >
        <div class="card game-list-card overflow-hidden">
          <div class="game-list-card__layout">
            <BaseCopyBlock
              :kicker="gamesStatus[game.game_id]?.status"
              :title="game.title"
              cta-label="Game details"
              :cta-url="publicPath(game.path)"
              stacked
              class="game-list-card__copy min-w-0 w-full"
            >
              <p class="mb-6 sm:mb-10">
                {{ game.description || 'No description available.' }}
              </p>
            </BaseCopyBlock>

            <NuxtImg
              :src="`/games/${game.game_id}${game.cover_image}`"
              :alt="`${game.name || game.title} cover art`"
              width="600"
              height="350"
              sizes="100vw md:80vw xl:50vw"
              loading="lazy"
              class="game-list-card__image"
            />
          </div>
        </div>
        
      </div>
    
  </div>
  </section>
</template>

<style  scoped>
@reference 'assets/css/main.css';
.filter-button {
  @apply px-4 py-2 bg-transparent rounded-full hover:bg-orange/50 transition-colors duration-300 font-display uppercase tracking-widest;
  &.active {
    @apply bg-orange text-background;
  }
}

.game-list-card {
  /* Card default child padding is too large beside a fixed-width image on mobile */
  & > .game-list-card__layout {
    @apply flex flex-col xl:flex-row xl:items-center gap-6 sm:gap-8 xl:gap-12
      p-4 sm:p-6 md:p-8 xl:p-10 min-w-0 w-full;
  }
}

.game-list-card__copy {
  @apply min-w-0 w-full xl:basis-5/12 xl:max-w-[42%] shrink;
}

.game-list-card__image {
  @apply w-full max-w-full min-w-0 h-auto rounded-lg drop-shadow-md border-4 border-orange
    object-cover aspect-video xl:flex-1;
}
</style>