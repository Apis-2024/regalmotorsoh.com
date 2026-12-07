<script setup>
import { computed, inject } from 'vue';
import { Link, usePage } from '@inertiajs/vue3';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import SeoHead from '@/Components/SeoHead.vue';
import MapEmbed from '@/Components/MapEmbed.vue';
import Icon from '@/Components/Icon.vue';

defineOptions({ layout: SiteLayout });

const site = computed(() => usePage().props.site || {});
const openContactModal = inject('openContactModal');

const topics = [
    {
        icon: 'car',
        title: 'Vehicle availability',
        text: 'Ask about a vehicle you saw online or tell us what type of car, truck, or SUV you need.',
        cta: 'Ask about a vehicle',
    },
    {
        icon: 'clock',
        title: 'Plan a visit',
        text: 'Call before traveling so our team can confirm availability and help arrange a convenient time.',
        cta: 'Schedule a visit',
    },
    {
        icon: 'shield',
        title: 'Documents & policies',
        text: 'Ask about Direct Purchase paperwork, Buyers Guides, or written warranty and guarantee terms.',
        cta: 'Ask about paperwork',
    },
];
</script>

<template>
    <SeoHead
        :title="`Contact ${site.short_name} in ${site.city}, ${site.state}`"
        :description="`Call ${site.phone}, send a vehicle inquiry, or get directions to ${site.short_name} at ${site.address}.`"
    />
    <section class="contact-utility-header">
        <div class="site-container">
            <nav class="breadcrumbs" aria-label="Breadcrumb"><Link href="/">Home</Link><span>/</span><span>Contact</span></nav>
            <div class="contact-utility-grid">
                <div>
                    <p class="dealer-kicker">Contact the dealership</p>
                    <h1>Call, visit, or send an inquiry.</h1>
                    <p>Have a vehicle in mind or planning a visit? Call our Youngstown line or send a message in English or Español.</p>
                </div>
                <a :href="`tel:${site.phone_tel}`" class="contact-phone-card" data-track-source="contact">
                    <Icon name="phone" />
                    <span>Call {{ site.short_name }}<template v-if="site.business_hours"> ({{ site.business_hours }})</template></span>
                    <strong>{{ site.phone }}</strong>
                </a>
            </div>
        </div>
    </section>

    <section class="contact-topics-strip" aria-label="Common inquiry topics">
        <div class="site-container contact-topics-grid">
            <article v-for="topic in topics" :key="topic.title" class="contact-topic-card">
                <Icon :name="topic.icon" />
                <div>
                    <h2>{{ topic.title }}</h2>
                    <p>{{ topic.text }}</p>
                    <button type="button" class="text-link" @click="openContactModal({ source: 'contact' })">
                        {{ topic.cta }} <Icon name="arrow-right" />
                    </button>
                </div>
            </article>
        </div>
    </section>

    <section class="site-section contact-practical">
        <div class="site-container contact-practical-grid">
            <div class="contact-details-panel">
                <h2>Dealership details</h2>
                <dl>
                    <div><dt>Address</dt><dd>{{ site.address }}</dd></div>
                    <div v-if="site.business_hours"><dt>Business hours</dt><dd>{{ site.business_hours }}</dd></div>
                    <div><dt>Phone</dt><dd><a :href="`tel:${site.phone_tel}`" data-track-source="contact">{{ site.phone }}</a></dd></div>
                    <div><dt>Languages</dt><dd>English and Español inquiries</dd></div>
                    <div><dt>Purchase terms</dt><dd>Direct Purchase Only - Full Payment Required at Time of Sale.</dd></div>
                </dl>
                <div class="button-row">
                    <button type="button" class="btn-primary" @click="openContactModal({ source: 'contact' })">Open Contact Form <Icon name="send" /></button>
                    <a :href="site.maps_directions_url || site.maps_url" target="_blank" rel="noopener noreferrer" class="btn-secondary">Get Directions <Icon name="external-link" /></a>
                </div>
                <p class="contact-form-note">The form requires an email address, a US phone number, and a preferred contact language. Do not include payment details or identity documents.</p>
            </div>
            <MapEmbed :src="site.maps_embed_url || ''" :title="`${site.short_name} at ${site.address}`" />
        </div>
    </section>
</template>
