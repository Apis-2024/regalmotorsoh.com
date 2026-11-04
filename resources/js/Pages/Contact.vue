<script setup>
import {computed} from 'vue';
import {usePage} from '@inertiajs/vue3';
import ContactForm from '@/Components/ContactForm.vue';
import MapEmbed from '@/Components/MapEmbed.vue';
import SeoHead from '@/Components/SeoHead.vue';
import Icon from '@/Components/Icon.vue';
const site = computed(() => usePage().props.site || {});
</script>
<template><SeoHead title="Contact Dano's 209 Auto Sales" :description="`Visit ${site.name} at ${site.address}, call ${site.phone}, or send a message.`" /><section class="bg-ink py-20 text-white"><div class="site-container"><p class="eyebrow text-brand-light">Port Jervis, NY</p><h1 class="mt-4 heading-xl">Let’s talk about your next vehicle.</h1><p class="mt-5 max-w-2xl text-lg text-white/70">Ask about a listing, plan a visit, or tell us what you are looking for.</p></div></section><section class="site-section"><div class="site-container grid gap-10 lg:grid-cols-[.85fr_1.15fr]"><aside class="rounded-2xl bg-surface-muted p-7"><h2 class="text-2xl font-bold">Visit or call us</h2><address class="mt-5 not-italic leading-7">{{ site.name }}<br>{{ site.address }}</address><a :href="`tel:${site.phone_tel}`" class="mt-5 flex items-center gap-2 font-bold text-brand"><Icon name="phone" />{{ site.phone }}</a><a v-if="site.email" :href="`mailto:${site.email}`" class="mt-3 block text-sm text-text-muted">{{ site.email }}</a><p v-if="site.business_hours" class="mt-6 border-t border-border pt-5 text-sm text-text-muted">{{ site.business_hours }}</p><a :href="site.maps_url" target="_blank" rel="noopener" class="btn-secondary mt-6">Directions <Icon name="external-link" /></a><MapEmbed v-if="site.maps_embed_url" :src="site.maps_embed_url" class="mt-7 overflow-hidden rounded-xl" :title="`Map to ${site.name}`" /></aside><div><p class="eyebrow">Send a message</p><h2 class="mt-3 text-3xl font-bold">How can we help?</h2><ContactForm class="mt-7" /></div></div></section></template>
