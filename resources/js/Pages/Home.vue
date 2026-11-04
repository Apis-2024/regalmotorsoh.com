<script setup>
import {computed, inject} from 'vue';
import {Head, Link, usePage} from '@inertiajs/vue3';
import Icon from '@/Components/Icon.vue';
import MapEmbed from '@/Components/MapEmbed.vue';
import VehicleCard from '@/Components/VehicleCard.vue';
import {dealerSchema} from '@/Services/dealerSchema';

const props = defineProps({featuredVehicles: {type: Array, default: () => []}});
const site = computed(() => usePage().props.site || {});
const openContactModal = inject('openContactModal');
const schema = computed(() => dealerSchema(site.value));
const types = ['Cars', 'SUVs', 'Trucks', 'Vans'];
const heroImage = '/images/danos-hero.png';
</script>

<template>
    <Head title="Used Vehicles in Port Jervis, NY" />
    <section class="relative isolate overflow-hidden bg-ink text-white">
        <img :src="heroImage" alt="Illustrative vehicles on a road near Port Jervis" class="absolute inset-0 -z-20 h-full w-full object-cover" fetchpriority="high">
        <div class="absolute inset-0 -z-10 bg-gradient-to-r from-ink via-ink/85 to-ink/25"></div>
        <div class="site-container flex min-h-[660px] items-end py-16 sm:items-center sm:py-24"><div class="max-w-3xl"><p class="eyebrow text-brand-light">Port Jervis, New York · Route 209</p><h1 class="mt-5 font-display text-5xl font-extrabold leading-[.92] tracking-tight sm:text-7xl">Find your next ride at <span class="text-brand-light">Dano’s 209.</span></h1><p class="mt-6 max-w-xl text-lg leading-8 text-white/80">Explore available vehicles and find the right fit for your everyday drive.</p><div class="mt-9 flex flex-wrap gap-3"><Link href="/inventory" class="btn-primary">Browse Inventory <Icon name="arrow-right" /></Link><button type="button" class="btn-light" @click="openContactModal({source: 'home_hero'})">Contact Us</button></div></div></div>
    </section>
    <section class="-mt-8 relative z-10"><div class="site-container"><div class="rounded-2xl bg-white p-5 shadow-xl ring-1 ring-black/5 sm:p-7"><p class="eyebrow">Start your search</p><div class="mt-4 grid gap-3 sm:grid-cols-4"><Link v-for="type in types" :key="type" href="/inventory" class="rounded-xl border border-border px-4 py-4 font-semibold transition hover:border-brand hover:bg-surface-muted">{{ type }} <Icon name="arrow-right" class="float-right" /></Link></div></div></div></section>
    <section class="site-section"><div class="site-container"><div class="flex flex-wrap items-end justify-between gap-6"><div><p class="eyebrow">Featured vehicles</p><h2 class="mt-3 heading-lg">Explore what’s available.</h2></div><Link href="/inventory" class="btn-secondary">View all inventory <Icon name="arrow-right" /></Link></div><div v-if="featuredVehicles.length" class="mt-10 grid gap-6 md:grid-cols-2 xl:grid-cols-3"><VehicleCard v-for="vehicle in featuredVehicles" :key="vehicle.id" :vehicle="vehicle" /></div><div v-else class="mt-10 rounded-2xl border border-dashed border-border bg-white p-10 text-center"><h3 class="text-2xl font-bold">Inventory updates often.</h3><p class="mx-auto mt-3 max-w-lg text-text-muted">Call or send a message if you are looking for a particular vehicle.</p></div></div></section>
    <section class="bg-ink py-16 text-white sm:py-24"><div class="site-container grid gap-12 lg:grid-cols-[1fr_.9fr]"><div><p class="eyebrow text-brand-light">The 209 approach</p><h2 class="mt-4 font-display text-4xl font-bold sm:text-6xl">A straightforward place to start your search.</h2></div><div class="grid gap-5 sm:grid-cols-2"><article v-for="item in [['Browse online','Review photos, details, and availability at your pace.'],['Ask questions','Call, message, or request information on a vehicle.'],['Plan a visit','Find us on US-209 in Port Jervis.'],['Trade-in conversation','Tell us about your current vehicle when you are ready.']]" :key="item[0]" class="border-l-2 border-brand pl-5"><h3 class="font-bold">{{ item[0] }}</h3><p class="mt-2 text-sm leading-6 text-white/65">{{ item[1] }}</p></article></div></div></section>
    <section class="site-section bg-white"><div class="site-container grid gap-10 lg:grid-cols-[.8fr_1.2fr]"><div><p class="eyebrow">Visit Dano’s 209</p><h2 class="mt-4 heading-lg">Right here in Port Jervis.</h2><address class="mt-6 not-italic leading-7"><strong>{{ site.name }}</strong><br>{{ site.address }}<br><a :href="`tel:${site.phone_tel}`" class="font-semibold text-brand">{{ site.phone }}</a></address><p v-if="site.business_hours" class="mt-5 text-sm text-text-muted">{{ site.business_hours }}</p><a :href="site.maps_url" target="_blank" rel="noopener" class="btn-dark mt-7">Get Directions <Icon name="external-link" /></a></div><MapEmbed v-if="site.maps_embed_url" :src="site.maps_embed_url" :title="`Map to ${site.name}`" class="min-h-[360px] overflow-hidden rounded-2xl" /></div></section>
</template>
