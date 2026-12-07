<script setup>
import { computed } from 'vue';
import { usePage } from '@inertiajs/vue3';

const props = defineProps({
    light: Boolean,
    compact: Boolean,
    markOnly: Boolean,
});

const site = computed(() => usePage().props.site || {});
const defaultLogo = computed(() => site.value.logo || '/images/brand/regal-motors-logo.svg');
</script>

<template>
    <picture class="brand-logo" :class="{ 'is-compact': compact, 'is-mark': markOnly }">
        <template v-if="markOnly">
            <img src="/favicon-regal.svg" :alt="site.short_name" width="64" height="64" decoding="sync">
        </template>
        <template v-else>
            <source v-if="compact" media="(max-width: 389px)" srcset="/favicon-regal.svg" type="image/svg+xml">
            <img
                :src="light ? '/images/brand/regal-motors-logo-light.svg' : defaultLogo"
                :alt="site.short_name"
                width="360"
                height="88"
                decoding="sync"
            >
        </template>
    </picture>
</template>
