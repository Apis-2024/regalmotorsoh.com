<script setup>
import { computed } from 'vue';
import { Link, usePage } from '@inertiajs/vue3';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import SeoHead from '@/Components/SeoHead.vue';
import TeamSection from '@/Components/TeamSection.vue';
import Icon from '@/Components/Icon.vue';
import PhotoHero from '@/Components/PhotoHero.vue';
defineOptions({ layout: SiteLayout });
const site = computed(() => usePage().props.site || {});
const help = [
    ['Vehicle selection', 'Compare vehicles, photos and specifications around what matters to you.'],
    ['Customer support', 'Reach our team with questions before a visit or while reviewing a listing.'],
    ['Inventory assistance', 'Ask about current availability and the details of a specific vehicle.'],
    ['Documentation', 'Discuss the purchase documents and vehicle information to review before you buy.'],
];
</script>

<template>
    <SeoHead :image="site.team?.[0]?.image" title="Our Team" :description="`Meet the ${site.name} team in ${site.city}, ${site.state}. Get help with vehicle selection, inventory questions and purchase documentation.`" />
    <PhotoHero image="/images/premium/about.webp" eyebrow="Talk with Regal Motors" title="A conversation that starts with you." description="Ask about a vehicle, discuss a visit, or request the information you need." />
    <section class="bg-ink text-white"><div class="site-container grid gap-10 py-16 sm:py-24 lg:grid-cols-[1.3fr_.7fr] lg:items-end">
        <div><p class="eyebrow text-brand-light">Our Team</p><h1 class="mt-5 max-w-4xl text-4xl font-bold leading-tight tracking-tight sm:text-6xl">Meet Our Team</h1><p class="mt-6 max-w-2xl text-lg leading-8 text-white/80">People to talk to. Details you can explore. A clear next step in your vehicle search.</p></div>
        <div><p class="text-sm leading-7 text-white/75">From your first inventory question to reviewing vehicle documents, start a conversation with our team.</p><Link href="/contact" class="btn-primary mt-6">Contact Us <Icon name="arrow-right" /></Link></div>
    </div></section>
    <section class="site-section bg-white"><div class="site-container grid gap-8 lg:grid-cols-2"><div><p class="eyebrow">A conversation that starts with you</p><h2 class="mt-4 heading-lg">Here to help you explore your options.</h2></div><div class="space-y-5 text-lg leading-8 text-text-muted"><p>Tell us what you need from your next vehicle. We can help you navigate current listings and identify the photos, specifications and available records to review.</p><p>Ask about a vehicle, discuss a visit, or request the purchase and policy documents for a particular listing. For transport questions, share your destination so availability can be checked.</p></div></div></section>
    <TeamSection :members="site.team || []" />
    <section class="site-section bg-white"><div class="site-container"><p class="eyebrow">How we help</p><h2 class="mt-4 heading-lg">Support for your next step.</h2><div class="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-4"><article v-for="(item, index) in help" :key="item[0]" class="rounded-xl border border-border bg-surface-muted p-6"><span class="text-sm font-bold text-brand">0{{ index + 1 }}</span><h3 class="mt-5 text-xl font-bold">{{ item[0] }}</h3><p class="mt-3 text-sm leading-7 text-text-muted">{{ item[1] }}</p></article></div></div></section>
    <section class="bg-ink text-white"><div class="site-container flex flex-col gap-8 py-16 lg:flex-row lg:items-center lg:justify-between"><div><p class="eyebrow text-brand-light">Let’s connect</p><h2 class="mt-4 text-3xl font-bold sm:text-4xl">Contact our team.</h2><p class="mt-4 max-w-xl leading-7 text-white/75">Have a vehicle in mind? Send us your questions or explore what is available.</p></div><div class="flex flex-wrap gap-3"><Link href="/contact" class="btn-primary">Contact Our Team</Link><Link href="/inventory" class="btn-light">Browse Inventory</Link></div></div></section>
</template>
