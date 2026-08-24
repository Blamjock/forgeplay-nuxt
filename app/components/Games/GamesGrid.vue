<script lang="ts" setup>
const { data } = await useAsyncData('games-list', () => {
  return queryCollection('games').select('title', 'path', 'game_id', 'cover_image','release_date','name', 'description').all();
});
const gamesFilters = [
  { text: 'Released', value: 'released' },
  { text: 'Work in Progress', value: 'in_progress' },
  { text: 'Concept', value: 'concept' },
  { text: 'All Games', value: 'all' },
]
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
const hasReleased = computed(() =>
  data.value?.some((game) => gamesStatus.value[game.game_id]?.status_id === 'released') ?? false
)
const currentFilter = ref(hasReleased.value ? 'released' : 'in_progress')
</script>

<template>
  <section class="mb-16">
    <ul class="flex gap-4 mb-8 flex-wrap justify-center">
      <li v-for="filter in gamesFilters" :key="filter.value" :class="{ 'filter-hidden': filter.value === 'released' }">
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
        <div class="card">
          <div class="game-card flex flex-col-reverse gap-6 md:flex-row md:items-center md:gap-10 lg:gap-16">
            <BaseCopyBlock
              :kicker="gamesStatus[game.game_id]?.status"
              :title="game.title"
              cta-label="Game details"
              :cta-url="game.path"
              class="w-full md:basis-5/12 md:shrink-0"
            >
              <p class="mb-10">
                {{ game.description || 'No description available.' }}
              </p>
            </BaseCopyBlock>

            <NuxtImg
              v-if="gameAssetSrc(game.game_id, game.cover_image)"
              :src="gameAssetSrc(game.game_id, game.cover_image)"
              :alt="game.title"
              width="600"
              height="350"
              class="game-card__cover w-full md:min-w-0 md:flex-1 rounded-lg drop-shadow-md border-4 border-orange"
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
.filter-hidden {
  display: none;
}

.game-card__cover {
  aspect-ratio: 12 / 7;
  object-fit: cover;
  object-position: center;
  height: auto;
  max-width: 100%;
}
</style>