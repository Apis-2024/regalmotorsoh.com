<script setup>
defineProps({image: String, eyebrow: String, title: String, description: String});
</script>
<template><section class="photo-hero"><img :src="image" alt="" width="1664" height="936" fetchpriority="high"><div class="photo-hero-shade"></div><div class="site-container photo-hero-content"><p class="eyebrow">{{ eyebrow }}</p><h1>{{ title }}</h1><p v-if="description" class="photo-hero-lede">{{ description }}</p><div v-if="$slots.default" class="mt-8 flex flex-wrap gap-3"><slot /></div></div></section></template>
