<script lang="ts" setup>
usePageSeo({
  title: 'Join the Test',
  description:
    'Become a ForgePlay Studio beta tester: try our games early, share feedback, and unlock exclusive content.',
  noindex: true,
})

useSchemaOrg([
  defineWebPage({
    name: 'Join the Test',
    description:
      'Become a ForgePlay Studio beta tester: try our games early, share feedback, and unlock exclusive content.',
  }),
])

const { data: games } = await useAsyncData('join_test_games', () => {
  return queryCollection('games')
    .select('title', 'path', 'game_id', 'name', 'genre', 'cover_image', 'icon', 'description')
    .all()
})
</script>

<template>
  <main id="main" class="join-test-page">
    <section class="page-hero">
      <div class="page-hero__inner">
        <div>
          <h1 class="page-title w-min">
            Join the Test
          </h1>
        </div>
        <div class="lg:basis-1/2 prose-forgeplay text-lg">
          <p>
            Want early access to ForgePlay games? Join our tester community, pick the projects you care about, and help us shape builds before launch.
          </p>
          <p>
            Testers get exclusive previews, a direct line to the team, and the chance to influence gameplay, balance, and accessibility.
          </p>
        </div>
      </div>
    </section>

    <section class="relative py-16">
      <BaseGridBg />
      <div class="wrapper-grid space-y-10">
        <BaseCopyBlock
          kicker="How it works"
          title="Three simple steps to start testing"
          cta-label="Talk to us"
          cta-url="/contact/"
          class="highlight"
        >
          <ol class="sm:text-lg mb-6 list-decimal pl-5 space-y-3">
            <li>Join our Discord and introduce yourself in the tester channel.</li>
            <li>Tell us which games you want to try and on which platforms.</li>
            <li>Play builds, share feedback, and unlock exclusive tester content.</li>
          </ol>
        </BaseCopyBlock>

        <div class="grid gap-6 md:grid-cols-2 xl:grid-cols-3">
          <article
            v-for="game in games"
            :key="game.game_id"
            class="card glass min-w-0"
          >
            <div class="flex flex-col gap-4 min-w-0">
              <div class="flex items-center gap-4 min-w-0">
                <NuxtImg
                  :src="`/games/${game.game_id}${game.icon}`"
                  :alt="game.name"
                  class="size-14 shrink-0 rounded-xl border border-foreground object-contain"
                  width="56"
                  height="56"
                />
                <div class="min-w-0 flex-1">
                  <h2 class="text-xl font-display text-yellow break-words">
                    {{ game.name }}
                  </h2>
                  <p v-if="game.genre" class="text-sm uppercase tracking-widest text-orange break-words">
                    {{ game.genre }}
                  </p>
                </div>
              </div>
              <p class="text-sm sm:text-base grow">
                {{ game.description }}
              </p>
              <NuxtLink class="btn btn-ghost self-start max-w-full" :to="publicPath(game.path)">
                <span class="truncate">Discover {{ game.name }}</span>
              </NuxtLink>
            </div>
          </article>
        </div>

        <div class="flex flex-wrap gap-4 justify-center pt-6">
          <NuxtLink
            class="btn"
            href="https://discord.gg/EvHayMjaUT"
            target="_blank"
            rel="noopener noreferrer"
          >
            Join Discord
          </NuxtLink>
          <NuxtLink class="btn btn-ghost" to="/contact/">
            Contact the team
          </NuxtLink>
        </div>
      </div>
    </section>
  </main>
</template>

<style scoped>
@reference 'assets/css/main.css';
.page-hero {
  @apply py-20 px-6 md:px-12 lg:px-20;
  .page-hero__inner {
    @apply flex flex-col justify-center md:flex-row md:justify-between items-start gap-8;
  }
}
</style>
