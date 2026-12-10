<script lang="ts" setup>
const props = defineProps<{
  kicker?: string;
  title?: string;
  ctaLabel: string;
  ctaUrl: string;
  bgImage?: string;
  bgImageMobile?: string;
}>();
const sectionBg = computed(() => {
  return props.bgImage ? `url(${props.bgImage})` : '';
});
const sectionBgMobile = computed(() => {
  return props.bgImageMobile ? `url(${props.bgImageMobile})` : sectionBg.value;
});
</script>

<template>
  <section class="cta-section">
    
    <div class="grid grid-cols-1 md:grid-cols-2 gap-8 xl:gap-10  items-start">
      <div class="card card--secondary">
        <BaseCopyBlock
          :kicker="kicker"
          :title="title"
          :cta-label="ctaLabel"
          :cta-url="ctaUrl"
        
          >
        
            <slot/>
        
        
        </BaseCopyBlock>
      </div>
      
      
    </div>
    
  </section>
</template>

<style scoped>
.cta-section {
  --section-bg: v-bind(sectionBg);
  --section-bg-mobile: v-bind(sectionBgMobile);
  background-image: var(--section-bg);
  background-size: cover;
  background-position: center;
  padding-block: 2.75rem;
}

@media (max-width: 767px) {
  .cta-section {
    background-image: var(--section-bg-mobile);
  }
}
</style>