<script setup>
import { computed, inject } from 'vue';
import { Link, usePage } from '@inertiajs/vue3';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import SeoHead from '@/Components/SeoHead.vue';
import Icon from '@/Components/Icon.vue';
import PageBanner from '@/Components/PageBanner.vue';

defineOptions({ layout: SiteLayout });

const props = defineProps({
    information: { type: Object, required: true },
});

const site = computed(() => usePage().props.site || {});
const openContactModal = inject('openContactModal');
const isWarranty = computed(() => String(props.information?.title || '').toLowerCase().includes('warranty'));
const companionLink = computed(() => isWarranty.value
    ? { href: '/guarantee', label: '72-Hour / 250-Mile Guarantee' }
    : { href: '/warranty', label: '90-Day / 3,000-Mile Limited Warranty' });

const checklistDocs = computed(() => isWarranty.value
    ? [
        'Federal Buyers Guide displayed for the specific vehicle',
        'Written 90-day / 3,000-mile limited warranty schedule & exclusions',
        'Signed bill of sale showing purchase date and starting mileage',
        'Administrator claim authorization instructions before any repair work',
    ]
    : [
        'Written 72-hour / 250-mile guarantee agreement for your stock number',
        'Recorded delivery timestamp and starting odometer documentation',
        'Return notice, inspection, keys, and condition requirements',
        'Signed direct-purchase closing receipt and dealership contact details',
    ]);
</script>

<template>
    <SeoHead
        :title="information.title"
        :description="`${information.description} Contact ${site.short_name} in ${site.city}, ${site.state}.`"
    />

    <PageBanner
        :eyebrow="information.eyebrow"
        :title="information.title"
        :description="information.description"
        action-label="Browse Inventory"
        action-href="/inventory"
        :breadcrumb="isWarranty ? 'Warranty' : 'Guarantee'"
        :variant="isWarranty ? 'warranty' : 'guarantee'"
    />

    <!-- Key Policy Metrics Strip -->
    <section class="buyer-highlight-strip" :class="{ 'is-guarantee': !isWarranty }">
        <div class="site-container">
            <article v-for="([label, text], index) in information.highlights" :key="label">
                <span>0{{ index + 1 }}</span>
                <div>
                    <p>{{ label }}</p>
                    <strong>{{ text }}</strong>
                </div>
            </article>
        </div>
    </section>

    <!-- Policy Details Cards -->
    <section class="site-section buyer-details">
        <div class="site-container">
            <div class="buyer-details-heading">
                <div>
                    <p class="dealer-kicker">{{ isWarranty ? 'Coverage Terms Overview' : 'Return Policy Overview' }}</p>
                    <h2>{{ information.headline }}</h2>
                </div>
                <p>{{ information.overview }}</p>
            </div>

            <div class="buyer-card-grid" :class="{ 'is-stacked': !isWarranty }">
                <article v-for="([title, text], index) in information.sections" :key="title">
                    <span>{{ String(index + 1).padStart(2, '0') }}</span>
                    <div>
                        <h3>{{ title }}</h3>
                        <p>{{ text }}</p>
                    </div>
                </article>
            </div>
        </div>
    </section>

    <!-- Balanced 2-Column Process & Document Checklist Section -->
    <section class="site-section buyer-process">
        <div class="site-container buyer-process-layout">
            <div class="buyer-process-content">
                <div class="buyer-process-heading">
                    <p class="eyebrow">Before You Complete Your Purchase</p>
                    <h2>Three Essential Steps for Buyers.</h2>
                    <p class="buyer-process-subcopy">
                        Direct Purchase Only - Full Payment Required at Time of Sale. Review all applicable written documents with our {{ site.city }} team before purchase.
                    </p>
                </div>

                <ol>
                    <li>
                        <span>01</span>
                        <div>
                            <h3>Confirm Vehicle Eligibility</h3>
                            <p>Ask our team whether the policy applies to the specific stock number you are considering.</p>
                        </div>
                    </li>
                    <li>
                        <span>02</span>
                        <div>
                            <h3>Review the Written Terms</h3>
                            <p>Read the Buyers Guide, coverage limits, conditions, exclusions, and claim or return procedures before signing.</p>
                        </div>
                    </li>
                    <li>
                        <span>03</span>
                        <div>
                            <h3>Retain Your Signed Documents</h3>
                            <p>Keep your signed paperwork, starting mileage record, and dealership contact information with your vehicle files.</p>
                        </div>
                    </li>
                </ol>
            </div>

            <aside class="buyer-process-panel" aria-label="Purchase paperwork checklist">
                <p class="dealer-kicker">Document checklist</p>
                <h3>What to review before signing</h3>
                <ul class="buyer-checklist">
                    <li v-for="item in checklistDocs" :key="item">
                        <Icon name="check" />
                        <span>{{ item }}</span>
                    </li>
                </ul>

                <div class="buyer-panel-contact">
                    <div>
                        <span>Questions about a specific vehicle?</span>
                        <a :href="`tel:${site.phone_tel}`" :data-track-source="isWarranty ? 'warranty' : 'guarantee'">
                            <Icon name="phone" /> {{ site.phone }}
                        </a>
                    </div>
                    <p>{{ site.address }} · {{ site.business_hours }}</p>
                </div>

                <div class="buyer-panel-actions">
                    <button
                        type="button"
                        class="btn-primary"
                        @click="openContactModal({ source: isWarranty ? 'warranty' : 'guarantee' })"
                    >
                        <span>Ask Our Team</span>
                        <Icon name="arrow-right" />
                    </button>
                    <Link :href="companionLink.href" class="btn-outline-light">
                        {{ companionLink.label }}
                    </Link>
                </div>
            </aside>
        </div>
    </section>
</template>
