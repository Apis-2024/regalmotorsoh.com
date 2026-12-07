<script setup>
import { computed, inject, reactive } from 'vue';
import { Link, router, usePage } from '@inertiajs/vue3';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import SeoHead from '@/Components/SeoHead.vue';
import Icon from '@/Components/Icon.vue';
import VehicleCard from '@/Components/VehicleCard.vue';
import GoogleReviewsSection from '@/Components/GoogleReviewsSection.vue';
import LocationSection from '@/Components/LocationSection.vue';
import CatalogPreviewNotice from '@/Components/CatalogPreviewNotice.vue';
import FaqAccordion from '@/Components/FaqAccordion.vue';

defineOptions({ layout: SiteLayout });

const props = defineProps({
    totalVehicles: { type: Number, default: 0 },
    featuredVehicles: { type: Array, default: () => [] },
    vehicleCategories: { type: Array, default: () => [] },
    googleReviews: { type: Object, default: () => ({ status: 'fallback', reviews: [] }) },
    makes: { type: Array, default: () => [] },
    models: { type: Array, default: () => [] },
    catalogPreview: { type: Boolean, default: false },
});

const page = usePage();
const site = computed(() => page.props.site || {});
const openContactModal = inject('openContactModal');
const hasInventory = computed(() => props.featuredVehicles.length > 0);
const inventoryPath = computed(() => props.catalogPreview ? '/catalog-preview/inventory' : '/inventory');
const search = reactive({
    q: '', make: '', model: '', body_type: '',
    year_from: '', year_to: '', price_min: '', price_max: '', mileage_min: '', mileage_max: '',
});
const filteredModels = computed(() => props.models.filter((model) => !search.make || model.make_slug === search.make));
const bodyOptionLabels = {
    sedan: 'Sedan', suv: 'SUV', truck: 'Truck', coupe: 'Coupe', hatchback: 'Hatchback',
    van: 'Van', wagon: 'Wagon', convertible: 'Convertible',
};
const homeQuestions = [
    ['Can I ask about a vehicle online?', 'Yes. Send an inquiry from a vehicle listing or contact our team. We will confirm availability, pricing, and the details that matter to you.'],
    ['What should I review before buying?', 'Ask for the Buyers Guide and the written purchase, limited warranty, and guarantee terms for the vehicle you choose. Full payment is required at the time of sale.'],
];
const submitSearch = () => router.get(inventoryPath.value, Object.fromEntries(
    Object.entries(search).filter(([, value]) => value !== '' && value !== null),
));

const schema = computed(() => ({
    '@context': 'https://schema.org',
    '@type': 'AutoDealer',
    name: site.value.short_name,
    url: `https://${site.value.domain}`,
    telephone: site.value.phone_tel,
    openingHoursSpecification: (site.value.opening_hours || []).map((hours) => ({
        '@type': 'OpeningHoursSpecification',
        dayOfWeek: hours.days,
        opens: hours.opens,
        closes: hours.closes,
    })),
    address: {
        '@type': 'PostalAddress',
        streetAddress: site.value.address?.split(',')[0],
        addressLocality: site.value.city,
        addressRegion: site.value.state,
        postalCode: site.value.zip,
        addressCountry: 'US',
    },
}));
</script>

<template>
    <SeoHead
        :title="`Used Cars in ${site.city}, ${site.state}`"
        :description="`Shop pre-owned cars, trucks, and SUVs from ${site.short_name} in ${site.city}, ${site.state_name}. Browse inventory or contact our local team.`"
        :schema="schema"
        :robots="catalogPreview ? 'noindex,nofollow' : 'index,follow'"
    />

    <CatalogPreviewNotice v-if="catalogPreview" />

    <section class="dealer-hero">
        <div class="site-container dealer-hero-grid">
            <div class="dealer-hero-copy">
                <p class="dealer-kicker">REGAL MOTORS · YOUNGSTOWN, OHIO</p>
                <h1>Find a vehicle that feels right.</h1>
                <p>Explore pre-owned cars, trucks, and SUVs in Youngstown. Start with the inventory, then talk directly with our team about the details.</p>
                <div class="dealer-hero-actions">
                    <Link :href="inventoryPath" class="btn-primary">Browse Inventory <Icon name="arrow-right" /></Link>
                    <a :href="`tel:${site.phone_tel}`" class="btn-secondary" data-track-source="home_hero"><Icon name="phone" /> {{ site.phone }}</a>
                    <button type="button" class="btn-outline-light" @click="openContactModal({ source: 'home_hero' })">Ask a Question</button>
                </div>
                <div class="dealer-hero-meta" aria-label="Dealership highlights">
                    <span><Icon name="shield" /> Direct Purchase Only - Full Payment Required at Time of Sale.</span>
                    <span><Icon name="check" /> Shop online, then speak with us directly</span>
                </div>
            </div>

            <div class="dealer-hero-visual">
                <figure class="dealer-hero-photo">
                    <img
                        src="/images/regal/home-showroom-hero.webp"
                        sizes="(max-width: 1120px) 100vw, 480px"
                        alt="White car in a bright showroom, with its front wheel and side profile in view"
                        width="1920"
                        height="1280"
                        fetchpriority="high"
                        decoding="async"
                    >
                </figure>
                <aside class="dealer-hero-visit-bar" aria-label="Dealership information">
                    <dl>
                        <div><dt>Location</dt><dd>{{ site.address }}</dd></div>
                        <div v-if="site.business_hours"><dt>Hours</dt><dd>{{ site.business_hours }}</dd></div>
                    </dl>
                    <a :href="site.maps_directions_url || site.maps_url" target="_blank" rel="noopener noreferrer" class="text-link">Get Directions <Icon name="external-link" /></a>
                </aside>
            </div>
        </div>
    </section>

    <section class="dealer-search" aria-label="Vehicle search">
        <div class="site-container">
            <form v-if="hasInventory" class="dealer-search-form" @submit.prevent="submitSearch">
                <div class="dealer-search-heading"><strong>Search inventory</strong><span>Filter current listings by keyword, make, model, year, price, mileage, or body style.</span></div>
                <label><span>Keyword or stock #</span><input v-model="search.q" type="search" maxlength="120" placeholder="Make, model, or stock number" class="form-input-dark"></label>
                <label><span>Make</span><select v-model="search.make" class="form-select-dark" @change="search.model = ''"><option value="">All makes</option><option v-for="make in makes" :key="make.slug" :value="make.slug">{{ make.name }}</option></select></label>
                <label><span>Model</span><select v-model="search.model" class="form-select-dark"><option value="">All models</option><option v-for="model in filteredModels" :key="model.slug" :value="model.slug">{{ model.name }}</option></select></label>
                <label><span>Body type</span><select v-model="search.body_type" class="form-select-dark"><option value="">All styles</option><option v-for="category in vehicleCategories" :key="category.type" :value="category.type">{{ bodyOptionLabels[category.type] || category.type }}</option></select></label>
                <fieldset class="dealer-search-range">
                    <legend>Year</legend>
                    <div class="dealer-search-range-inputs">
                        <input v-model="search.year_from" type="number" min="1900" inputmode="numeric" aria-label="From year" placeholder="From" class="form-input-dark">
                        <input v-model="search.year_to" type="number" min="1900" inputmode="numeric" aria-label="To year" placeholder="To" class="form-input-dark">
                    </div>
                </fieldset>
                <fieldset class="dealer-search-range">
                    <legend>Price ($)</legend>
                    <div class="dealer-search-range-inputs">
                        <input v-model="search.price_min" type="number" min="0" inputmode="numeric" aria-label="Minimum price" placeholder="From" class="form-input-dark">
                        <input v-model="search.price_max" type="number" min="0" inputmode="numeric" aria-label="Maximum price" placeholder="To" class="form-input-dark">
                    </div>
                </fieldset>
                <fieldset class="dealer-search-range">
                    <legend>Mileage (mi)</legend>
                    <div class="dealer-search-range-inputs">
                        <input v-model="search.mileage_min" type="number" min="0" inputmode="numeric" aria-label="Minimum mileage" placeholder="From" class="form-input-dark">
                        <input v-model="search.mileage_max" type="number" min="0" inputmode="numeric" aria-label="Maximum mileage" placeholder="To" class="form-input-dark">
                    </div>
                </fieldset>
                <button type="submit" class="btn-primary"><Icon name="search" /> Search</button>
            </form>
            <div v-else class="dealer-search-empty">
                <div><strong>Looking for a particular car, truck, or SUV?</strong><span>Call or message our team and tell us what you have in mind.</span></div>
                <button type="button" class="btn-secondary" @click="openContactModal({ source: 'home_empty_inventory' })">Contact Our Team</button>
            </div>
        </div>
    </section>

    <section class="dealer-inventory site-section">
        <div class="site-container">
            <div class="dealer-section-head">
                <div>
                    <p class="dealer-kicker">Current inventory</p>
                    <h2>Vehicles available now</h2>
                </div>
                <Link :href="inventoryPath" class="text-link">View all inventory <Icon name="arrow-right" /></Link>
            </div>

            <div v-if="featuredVehicles.length === 1" class="inventory-single-layout">
                <VehicleCard :vehicle="featuredVehicles[0]" :base-path="inventoryPath" />
                <aside class="inventory-single-aside">
                    <p class="dealer-kicker">Youngstown inventory</p>
                    <h3>Looking for a specific body style or budget?</h3>
                    <p>Tell us the body style, price range, or features you need. We will help you check the vehicles currently available.</p>
                    <dl class="inventory-aside-facts">
                        <div><dt>Phone</dt><dd><a :href="`tel:${site.phone_tel}`" data-track-source="home_hero">{{ site.phone }}</a></dd></div>
                        <div v-if="site.business_hours"><dt>Hours</dt><dd>{{ site.business_hours }}</dd></div>
                        <div><dt>Terms</dt><dd>Direct Purchase Only - Full Payment Required at Time of Sale.</dd></div>
                    </dl>
                    <div class="button-row">
                        <button type="button" class="btn-primary" @click="openContactModal({ source: 'home_hero' })">Ask Our Team <Icon name="send" /></button>
                        <Link :href="inventoryPath" class="btn-secondary">Open Full Catalog</Link>
                    </div>
                </aside>
            </div>

            <div v-else-if="featuredVehicles.length" class="vehicle-grid">
                <VehicleCard
                    v-for="vehicle in featuredVehicles"
                    :key="vehicle.id"
                    :vehicle="vehicle"
                    :base-path="inventoryPath"
                />
            </div>

            <div v-else class="inventory-empty-compact">
                <Icon name="car" />
                <div><h3>Searching for your next vehicle?</h3><p>Call before visiting and our team will help you check what is currently available.</p></div>
                <a :href="`tel:${site.phone_tel}`" class="btn-dark" data-track-source="home_empty_inventory"><Icon name="phone" /> Call {{ site.phone }}</a>
            </div>
        </div>
    </section>

    <section class="dealer-about site-section">
        <div class="site-container dealer-about-grid">
            <div>
                <p class="dealer-kicker">Meet Regal Motors</p>
                <h2>Local to Youngstown. Ready to help you move.</h2>
                <p>At Regal Motors, the conversation starts with the vehicle you want and the questions you have. Browse current listings or reach us directly.</p>
                <p>Find us at {{ site.address }}. Call before visiting to confirm the vehicle you want to see is available.</p>
                <div class="dealer-about-facts">
                    <div><span>Phone</span><a :href="`tel:${site.phone_tel}`" data-track-source="home_about">{{ site.phone }}</a></div>
                    <div><span>Location</span><strong>{{ site.city }}, {{ site.state }}</strong></div>
                    <div><span>Purchase</span><strong>Full payment at sale</strong></div>
                </div>
                <div class="button-row">
                    <Link href="/about" class="btn-secondary">About the dealership</Link>
                    <Link href="/our-team" class="btn-secondary">Meet our team</Link>
                    <button type="button" class="btn-dark" @click="openContactModal({ source: 'home_about' })">Contact dealer</button>
                </div>
            </div>
            <figure class="dealer-photo-frame">
                <img
                    src="/images/regal/meet-regal-motors.webp"
                    sizes="(max-width: 767px) 100vw, 44vw"
                    alt="Close view of a white SUV headlight in a showroom"
                    width="1280"
                    height="853"
                    loading="lazy"
                    decoding="async"
                >
            </figure>
        </div>
    </section>

    <section class="purchase-info-strip site-section">
        <div class="site-container">
            <div class="dealer-section-head"><div><p class="dealer-kicker">Know the terms</p><h2>Clear information before you buy.</h2></div></div>
            <div class="purchase-info-grid">
                <article><Icon name="tag" /><div><h2>Direct purchase</h2><p>Direct Purchase Only - Full Payment Required at Time of Sale. Review all written transaction documents before buying.</p></div></article>
                <article><Icon name="shield" /><div><h2>Limited warranty</h2><p>Qualifying vehicles may include a 90-day / 3,000-mile limited warranty governed by the written agreement.</p><Link href="/warranty">Warranty details</Link></div></article>
                <article><Icon name="check" /><div><h2>72-hour guarantee</h2><p>Qualifying vehicles may be eligible under the written 72-hour / 250-mile guarantee terms and conditions.</p><Link href="/guarantee">Guarantee details</Link></div></article>
            </div>
        </div>
    </section>

    <section class="regal-faq site-section">
        <div class="site-container regal-faq-grid">
            <div><p class="dealer-kicker">Good to know</p><h2>Questions before your visit?</h2><p>Call <a :href="'tel:' + site.phone_tel" data-track-source="home_faq">{{ site.phone }}</a> for details about a vehicle or your purchase.</p></div>
            <FaqAccordion :items="homeQuestions" />
        </div>
    </section>

    <GoogleReviewsSection :google-reviews="googleReviews" />

    <LocationSection />
</template>
