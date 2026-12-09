<script lang="ts" setup>
import { NuxtImg } from '#components'

const items = [
  {
    icon: 'design.svg',
    title: 'Design',
    description: 'We build solid gameplay and stable systems, focusing on pure fun and purposeful player experiences.',
  },
  {
    icon: 'development.svg',
    title: 'Development',
    description: 'We write clean, optimized code to bring game mechanics to life across mobile, PC, and consoles.',
  },
  {
    icon: 'baloon.svg',
    title: 'Storytelling',
    description: 'We invent stories and interactive worlds that keep players engaged while delivering meaningful messages.',
  },
]
</script>

<template>
  <div class="grid grid-cols-1 md:grid-cols-3 md:max-lg:gap-4 gap-6">
    <div v-for="(item, index) in items" :key="index" class="card glass">
      <div class="flex flex-col gap-4">
        <NuxtImg :src="`/images/icons/${item.icon}`" :alt="`${item.title} icon`" class="w-20 h-20" loading="lazy" width="80" height="80" />
        <h3 class="text-lg font-semibold text-yellow">
          {{ item.title }}
        </h3>
        <p>{{ item.description }}</p>
      </div>
      <SvgNoiseBg class="p-0 rounded-[inherit] opacity-10" />
    </div>
  </div>
</template>
