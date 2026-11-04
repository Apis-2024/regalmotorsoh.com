<script setup>
import PhotoHero from "@/Components/PhotoHero.vue";
import {computed, inject} from 'vue';
import {usePage} from '@inertiajs/vue3';
import MapEmbed from '@/Components/MapEmbed.vue';
import SeoHead from '@/Components/SeoHead.vue';
import Icon from '@/Components/Icon.vue';
const openContactModal = inject('openContactModal');
const site = computed(() => usePage().props.site || {});
</script>
<template><SeoHead title="Contact Dano's 209 Auto Sales" :description="`Visit ${site.name} at ${site.address}, call ${site.phone}, or send a message.`" /><PhotoHero image="/images/premium/contact.webp" eyebrow="Let’s connect" title="Good questions deserve a conversation." description="Ask about a vehicle, discuss a visit, or share what you are looking for. We are here on Route 209 in Port Jervis." /><section class="site-section"><div class="site-container grid items-start gap-10 lg:grid-cols-[1.15fr_.85fr]"><aside class="rounded-2xl bg-surface-muted p-7"><h2 class="text-2xl font-bold">Visit or call us</h2><address class="mt-5 not-italic leading-7">{{ site.name }}<br>{{ site.address }}</address><a :href="`tel:${site.phone_tel}`" class="mt-5 flex items-center gap-2 font-bold text-brand"><Icon name="phone" />{{ site.phone }}</a><a v-if="site.email" :href="`mailto:${site.email}`" class="mt-3 block text-sm text-text-muted">{{ site.email }}</a><p v-if="site.business_hours" class="mt-6 border-t border-border pt-5 text-sm text-text-muted">{{ site.business_hours }}</p><a :href="site.maps_url" target="_blank" rel="noopener" class="btn-secondary mt-6">Directions <Icon name="external-link" /></a><MapEmbed v-if="site.maps_embed_url" :src="site.maps_embed_url" class="mt-7 overflow-hidden rounded-xl" :title="`Map to ${site.name}`" /></aside><div><p class="eyebrow">Send a message</p><h2 class="mt-3 text-3xl font-bold">How can we help?</h2><p class="mt-5 max-w-lg leading-8 text-text-muted">Tell us about the vehicle you have in mind or ask a question before your visit.</p><button type="button" class="btn-primary mt-7" @click="openContactModal({source: 'contact_page'})">Send a message ↗</button></div></div></section></template>
