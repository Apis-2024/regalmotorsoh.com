<script setup>
import { computed, inject } from 'vue';
import { Link, usePage } from '@inertiajs/vue3';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import SeoHead from '@/Components/SeoHead.vue';
import LocationSection from '@/Components/LocationSection.vue';
import Icon from '@/Components/Icon.vue';

defineOptions({ layout: SiteLayout });

const site = computed(() => usePage().props.site || {});
const openContactModal = inject('openContactModal', null);
const teamPreview = computed(() => (Array.isArray(site.value.team) ? site.value.team.slice(0, 4) : []));

const offerings = [
    {
        icon: 'car',
        title: 'Pre-owned vehicles',
        text: 'Explore pre-owned cars, trucks, and SUVs available through Regal Motors in Youngstown.',
    },
    {
        icon: 'phone',
        title: 'Direct local contact',
        text: 'Call or send a message when you want help with a vehicle or plan to visit the dealership.',
    },
    {
        icon: 'check',
        title: 'English and Español support',
        text: 'Choose English or Español as your preferred contact language in an inquiry form.',
    },
    {
        icon: 'shield',
        title: 'Purchase information',
        text: 'Review the Buyers Guide, title paperwork, and any written warranty or guarantee terms before you buy.',
    },
];

const purchaseSteps = [
    {
        title: 'Find a vehicle',
        text: 'Browse online or contact our team with the type of car, truck, or SUV you need.',
    },
    {
        title: 'Ask questions',
        text: 'Call or send an inquiry about the vehicle, pricing, features, or a convenient time to visit.',
    },
    {
        title: 'See it in person',
        text: 'Arrange a visit and look over the vehicle and its Buyers Guide.',
    },
    {
        title: 'Review and purchase',
        text: 'Read the written terms, complete payment in full, and keep your signed purchase documents.',
    },
];
</script>

<template>
    <SeoHead
        :title="`About ${site.short_name} in ${site.city}, ${site.state}`"
        :description="`Learn about ${site.short_name} at ${site.address}: how to shop inventory, direct purchase steps, warranty, and guarantee.`"
    />

    <!-- Editorial About Header (distinct from generic PageBanner) -->
    <section class="about-editorial-hero">
        <div class="site-container about-editorial-grid">
            <div>
                <nav class="breadcrumbs" aria-label="Breadcrumb">
                    <Link href="/">Home</Link>
                    <span aria-hidden="true">/</span>
                    <span>About Us</span>
                </nav>
                <p class="dealer-kicker">Independent used car dealer in {{ site.city }}, {{ site.state_name }}</p>
                <h1>About {{ site.short_name }}</h1>
                <p class="about-hero-lead">
                    We help drivers in Youngstown and nearby communities explore pre-owned vehicles and get direct answers before they buy.
                </p>
                <div class="button-row">
                    <Link href="/inventory" class="btn-primary">Browse Inventory <Icon name="arrow-right" /></Link>
                    <a :href="`tel:${site.phone_tel}`" class="btn-secondary" data-track-source="about"><Icon name="phone" /> {{ site.phone }}</a>
                    <button v-if="openContactModal" type="button" class="btn-dark" @click="openContactModal({ source: 'about' })">Ask a Question</button>
                </div>
            </div>

            <figure class="about-editorial-photo">
                <img src="/images/regal/home-showroom-hero.webp" alt="White car in a bright showroom, with its front wheel and side profile in view" width="1920" height="1280" fetchpriority="high" decoding="async">
            </figure>
        </div>
    </section>

    <!-- Shopping With Us -->
    <section class="site-section about-local-section">
        <div class="site-container about-shopping-grid">
            <figure class="about-shopping-photo">
                <img src="/images/regal/meet-regal-motors.webp" sizes="(max-width: 1024px) 100vw, 48vw" alt="Close view of a white SUV headlight in a showroom" width="1280" height="853" loading="lazy" decoding="async">
            </figure>
            <div class="about-local-copy">
                <p class="dealer-kicker">Shopping with us</p>
                <h2>Find Your Next Vehicle</h2>
                <p>Start with the current inventory, then call or send a message when a vehicle catches your eye. We can answer questions and help you plan a visit.</p>
                <ul class="about-shopping-list">
                    <li><Icon name="check" /> Clear vehicle information and pricing</li>
                    <li><Icon name="check" /> Direct help by phone or online inquiry</li>
                    <li><Icon name="check" /> English and Español inquiry options</li>
                    <li><Icon name="check" /> Written purchase, warranty, and guarantee terms</li>
                </ul>
                <div class="about-local-callout">
                    <Icon name="clock" />
                    <div>
                        <strong>Plan your visit</strong>
                        <p><span v-if="site.business_hours">{{ site.business_hours }} </span>Call <a :href="`tel:${site.phone_tel}`" data-track-source="about">{{ site.phone }}</a> with questions.</p>
                    </div>
                </div>
                <Link href="/inventory" class="btn-primary">Browse Inventory <Icon name="arrow-right" /></Link>
            </div>
        </div>
    </section>

    <!-- What We Offer -->
    <section class="site-section about-offerings-section">
        <div class="site-container">
            <div class="dealer-section-head">
                <div>
                    <p class="dealer-kicker">What we offer</p>
                    <h2>What We Offer</h2>
                </div>
                <p class="about-section-note">Direct Purchase Only - Full Payment Required at Time of Sale.</p>
            </div>
            <div class="about-offerings-grid">
                <article v-for="item in offerings" :key="item.title" class="about-offering-card">
                    <span class="about-offering-icon"><Icon :name="item.icon" /></span>
                    <h3>{{ item.title }}</h3>
                    <p>{{ item.text }}</p>
                </article>
            </div>
        </div>
    </section>

    <!-- How to Purchase -->
    <section class="site-section about-steps-section">
        <div class="site-container">
            <div class="dealer-section-head">
                <div>
                    <p class="dealer-kicker">How to purchase</p>
                    <h2>A simple path from shopping to purchase.</h2>
                </div>
                <Link href="/inventory" class="text-link">Start in Inventory <Icon name="arrow-right" /></Link>
            </div>
            <ol class="about-steps-grid">
                <li v-for="item in purchaseSteps" :key="item.title" class="about-step-item">
                    <h3>{{ item.title }}</h3>
                    <p>{{ item.text }}</p>
                </li>
            </ol>
        </div>
    </section>

    <!-- Warranty & Guarantee Summary Band -->
    <section class="site-section about-policies-section">
        <div class="site-container about-policies-grid">
            <article class="about-policy-card">
                <p class="dealer-kicker">Written coverage</p>
                <h2>90-Day / 3,000-Mile Limited Warranty</h2>
                <p>Qualifying vehicles may include a 90-day / 3,000-mile limited warranty, whichever comes first. Written coverage terms, exclusions, and claim instructions govern eligibility.</p>
                <Link href="/warranty" class="text-link">Read Warranty Information <Icon name="arrow-right" /></Link>
            </article>
            <article class="about-policy-card">
                <p class="dealer-kicker">Return window</p>
                <h2>72-Hour / 250-Mile Guarantee</h2>
                <p>Qualifying vehicles may be eligible under our written 72-hour / 250-mile guarantee policy. Review notice requirements, condition rules, and written terms before purchase.</p>
                <Link href="/guarantee" class="text-link">Read Guarantee Information <Icon name="arrow-right" /></Link>
            </article>
        </div>
    </section>

    <!-- Meet Our Team Preview -->
    <section v-if="teamPreview.length" class="site-section about-team-preview">
        <div class="site-container">
            <div class="dealer-section-head">
                <div>
                    <p class="dealer-kicker">Meet our team</p>
                    <h2>Meet Our Team</h2>
                    <p v-if="site.team_demo" class="team-demo-disclaimer">Concept profiles for design review.</p>
                </div>
                <Link href="/our-team" class="btn-secondary">View Our Team <Icon name="arrow-right" /></Link>
            </div>
            <div class="about-team-strip">
                <article v-for="member in teamPreview" :key="member.name" class="about-team-mini">
                    <img :src="member.image" :alt="`${member.name}, ${member.role} at ${site.name}`" width="640" height="800" loading="lazy" decoding="async">
                    <div>
                        <p class="team-card-role">{{ member.role }}</p>
                        <h3>{{ member.name }}</h3>
                    </div>
                </article>
            </div>
        </div>
    </section>

    <LocationSection />
</template>
