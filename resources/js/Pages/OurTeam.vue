<script setup>
import { computed, inject } from 'vue';
import { Link, usePage } from '@inertiajs/vue3';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import SeoHead from '@/Components/SeoHead.vue';
import PageBanner from '@/Components/PageBanner.vue';
import TeamSection from '@/Components/TeamSection.vue';
import Icon from '@/Components/Icon.vue';

defineOptions({ layout: SiteLayout });
const site = computed(() => usePage().props.site || {});
const teamMembers = computed(() => (Array.isArray(site.value.team) ? site.value.team : []));
const openContactModal = inject('openContactModal', null);
const help = [
    ['Vehicle questions', 'Ask about a vehicle, price, features, or what to expect when you visit.'],
    ['Visit planning', 'Call before traveling so the team can help plan your stop.'],
    ['Purchase documents', 'Review the Buyers Guide and the written terms that apply to the specific vehicle.'],
];
</script>

<template>
    <SeoHead title="Our Team" :description="`Contact the ${site.short_name} team in ${site.city}, ${site.state} about vehicles, availability, and dealership visits.`" :robots="site.team_demo ? 'noindex,nofollow' : 'index,follow'" />
    <PageBanner
        :eyebrow="site.short_name"
        title="Meet Our Team"
        :description="site.team_demo ? 'Concept team profiles for design review. Names and portraits are illustrative.' : 'Direct help with vehicle questions, dealership visits, and purchase paperwork.'"
        action-label="Browse Inventory"
        action-href="/inventory"
        breadcrumb="Our Team"
        variant="team"
    />
    <TeamSection v-if="teamMembers.length" :members="teamMembers" :show-heading="false" />
    <section class="site-section team-contact-page">
        <div class="site-container team-contact-grid">
            <div>
                <p class="dealer-kicker">How we can help</p>
                <h2>We are here to help.</h2>
                <p v-if="!teamMembers.length">Contact the dealership directly by phone or inquiry form and our Youngstown team will respond.</p>
                <p v-else>Call or send an inquiry before traveling. Our Youngstown team can answer your questions and help you plan a visit.</p>
                <div class="button-row">
                    <a :href="`tel:${site.phone_tel}`" class="btn-primary" data-track-source="team"><Icon name="phone" /> {{ site.phone }}</a>
                    <button v-if="openContactModal" type="button" class="btn-secondary" @click="openContactModal({ source: 'our_team' })">Send a message <Icon name="send" /></button>
                </div>
            </div>
            <div class="team-help-list">
                <article v-for="item in help" :key="item[0]"><Icon name="check" /><div><h3>{{ item[0] }}</h3><p>{{ item[1] }}</p></div></article>
                <Link href="/contact" class="text-link">Dealership contact details <Icon name="arrow-right" /></Link>
            </div>
        </div>
    </section>
</template>
