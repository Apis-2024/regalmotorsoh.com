<script setup>
import PhotoHero from "@/Components/PhotoHero.vue";
import {computed} from 'vue';
import {Link, usePage} from '@inertiajs/vue3';
import Icon from '@/Components/Icon.vue';
import LeadFormSection from '@/Components/LeadFormSection.vue';
import SeoHead from '@/Components/SeoHead.vue';
import TradeInForm from '@/Components/TradeInForm.vue';
const site = computed(() => usePage().props.site || {});
</script>
<template><SeoHead title="Value Your Trade in Port Jervis, NY" description="Tell Dano's 209 Auto Sales about your current vehicle and request a follow-up." /><PhotoHero image="/images/premium/trade.webp" eyebrow="Your next move" title="What comes next starts with what you drive." description="Share the year, make, model, mileage, and condition of your vehicle. Start a conversation about your next step." /><section class="site-section bg-surface-muted"><div class="site-container grid gap-7 md:grid-cols-3"><article v-for="item in [['Vehicle details','Year, make, model, mileage, and condition help start the conversation.'],['Send your request','Use the form below when you are ready.'],['Talk through next steps','We will review the information and follow up.']]" :key="item[0]" class="rounded-2xl bg-white p-6"><p class="eyebrow">Dano’s 209</p><h2 class="mt-3 text-xl font-bold">{{ item[0] }}</h2><p class="mt-3 text-sm leading-6 text-text-muted">{{ item[1] }}</p></article></div></section><LeadFormSection id="trade-in-request" eyebrow="Trade-in request" title="Tell us about your vehicle." description="Complete the form and Dano's 209 Auto Sales can contact you about your request."><template #aside><p>{{ site.name }}</p><p>{{ site.address }}</p><a :href="`tel:${site.phone_tel}`">{{ site.phone }}</a></template><TradeInForm /></LeadFormSection><section class="border-t border-border bg-white py-12"><div class="site-container flex flex-wrap items-center justify-between gap-5"><div><p class="eyebrow">Still browsing?</p><h2 class="mt-3 text-3xl font-bold">Explore available vehicles.</h2></div><Link href="/inventory" class="btn-secondary">Browse inventory <Icon name="arrow-right" /></Link></div></section></template>
