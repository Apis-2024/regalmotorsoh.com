<script setup>
import { computed } from 'vue';
import { usePage } from '@inertiajs/vue3';
const site = computed(() => usePage().props.site || {});
</script>

<template>
    <aside class="no-financing-notice" aria-label="Financing availability">
        <strong class="block text-sm font-extrabold tracking-wide">NO FINANCING AVAILABLE</strong>
        <p class="mt-1 text-sm leading-6">{{ site.financing_notice }}</p>
    </aside>
</template>
