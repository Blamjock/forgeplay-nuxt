<template>
  <span
    ref="spanRef"
    :class="cn('inline-block tabular-nums', props.class)"
  >
    {{ output }}
  </span>
</template>

<script setup lang="ts">
import { TransitionPresets, useElementVisibility, useTransition } from "@vueuse/core";



type TransitionsPresetsKeys = keyof typeof TransitionPresets;

interface NumberTickerProps {
  value?: number;
  direction?: "up" | "down";
  duration?: number;
  delay?: number;
  decimalPlaces?: number;
  class?: string;
  transition?: TransitionsPresetsKeys;
}

const spanRef = ref<HTMLSpanElement>();

const props = withDefaults(defineProps<NumberTickerProps>(), {
  value: 0,
  direction: "up",
  delay: 0,
  duration: 1000,
  decimalPlaces: 2,
  transition: "easeOutCubic",
  class: "",
});

// Start on the real value so prerendered HTML and crawlers do not see 0.
const transitionValue = ref(props.value);

const transitionOutput = useTransition(transitionValue, {
  delay: props.delay,
  duration: props.duration,
  transition: TransitionPresets[props.transition],
});

const output = computed(() => {
  return new Intl.NumberFormat("en-US", {
    minimumFractionDigits: props.decimalPlaces,
    maximumFractionDigits: props.decimalPlaces,
  }).format(Number(transitionOutput.value.toFixed(props.decimalPlaces)));
});

const isInView = useElementVisibility(spanRef, {
  threshold: 0,
});

const hasBeenInView = ref(false);

const startTicker = () => {
  if (hasBeenInView.value) {
    return;
  }
  hasBeenInView.value = true;
  transitionValue.value = props.direction === "down" ? 0 : props.value;
};

const stopIsInViewWatcher = watch(
  isInView,
  (isVisible) => {
    if (isVisible) {
      startTicker();
      stopIsInViewWatcher();
    }
  },
  { immediate: true },
);

onMounted(() => {
  // Fallback when IntersectionObserver never fires (common with SSR/prerendered stats).
  requestAnimationFrame(() => {
    if (!hasBeenInView.value) {
      startTicker();
      stopIsInViewWatcher();
    }
  });
});

watch(
  () => props.value,
  (newVal) => {
    if (hasBeenInView.value) {
      transitionValue.value = props.direction === "down" ? 0 : newVal;
    }
  },
);
</script>