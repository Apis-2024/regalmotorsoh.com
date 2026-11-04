<script setup>
import { Link, usePage } from '@inertiajs/vue3';
import { computed, inject, nextTick, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import Icon from '@/Components/Icon.vue';
import SeoHead from '@/Components/SeoHead.vue';
import SiteLayout from '@/Layouts/SiteLayout.vue';
import VehicleCard from '@/Components/VehicleCard.vue';
import { trackVehicleView } from '@/Services/metaTracking';
import { dealerSchema } from '@/Services/dealerSchema';

defineOptions({ layout: SiteLayout });
const props = defineProps({ vehicle: { type: Object, required: true }, relatedVehicles: { type: Array, default: () => [] } });
const site = computed(() => usePage().props.site || {});
const dealer = computed(() => site.value.short_name || "Dano's 209 Auto Sales");
const cityState = computed(() => `${site.value.city || 'Port Jervis'}, ${site.value.state || 'NY'}`);
const openContactModal = inject('openContactModal');
const activeIndex = ref(0); const lightboxOpen = ref(false);
const lightbox = ref(null);
let galleryTrigger = null;
const gallery = computed(() => { const mainPhoto = props.vehicle.main_image && !props.vehicle.main_image.endsWith('/product-placeholder.jpg') ? props.vehicle.main_image : null; const images = mainPhoto ? [{ url: mainPhoto, alt: props.vehicle.name }] : []; (props.vehicle.images || []).forEach((image) => { if (image.url && !image.url.endsWith('/product-placeholder.jpg') && !images.some((item) => item.url === image.url)) images.push({ url: image.url, alt: image.alt || props.vehicle.name }); }); return images; });
const activeImage = computed(() => gallery.value[activeIndex.value] || null);
const specs = computed(() => [['Condition', props.vehicle.condition], ['Model', props.vehicle.model], ['Mileage', props.vehicle.mileage], ['Transmission', props.vehicle.transmission], ['Drivetrain', props.vehicle.drivetrain], ['Engine', props.vehicle.engine], ['Body style', props.vehicle.body_type], ['Fuel type', props.vehicle.fuel_type], ['Exterior', props.vehicle.exterior_color], ['Interior', props.vehicle.interior_color], ['VIN', props.vehicle.vin], ['Stock number', props.vehicle.stock_number]].filter(([, value]) => value));
const keySpecs = computed(() => specs.value.filter(([label]) => ['Mileage', 'Transmission', 'Drivetrain', 'Engine', 'Body style'].includes(label)).slice(0, 5));
const vehicleFaq = computed(() => [['How do I ask about this vehicle?', `Use Ask About This Vehicle to send your contact details and questions, or call ${dealer.value} directly.`], ['Can I bring a trade-in?', 'Yes. The Sell or trade form lets you share the details of your current vehicle before you visit.']]);
const openInquiry = () => openContactModal({ source: 'vehicle_detail', vehicle: { id: props.vehicle.id, name: props.vehicle.name, stock_number: props.vehicle.stock_number, main_image: props.vehicle.main_image, year: props.vehicle.year, make: props.vehicle.make, model: props.vehicle.model } });
const next = () => { if (gallery.value.length) activeIndex.value = (activeIndex.value + 1) % gallery.value.length; };
const previous = () => { if (gallery.value.length) activeIndex.value = activeIndex.value === 0 ? gallery.value.length - 1 : activeIndex.value - 1; };
const handleKeydown = (event) => {
    if (!lightboxOpen.value) return;
    if (event.key === 'Escape') { event.preventDefault(); lightboxOpen.value = false; }
    if (event.key === 'ArrowRight') next();
    if (event.key === 'ArrowLeft') previous();
    if (event.key === 'Tab') {
        const items = [...(lightbox.value?.querySelectorAll('button') || [])];
        if (event.shiftKey && document.activeElement === items[0]) { event.preventDefault(); items.at(-1)?.focus(); }
        else if (!event.shiftKey && document.activeElement === items.at(-1)) { event.preventDefault(); items[0]?.focus(); }
    }
};
watch(lightboxOpen, async (open) => {
    document.body.style.overflow = open ? 'hidden' : '';
    if (open) { galleryTrigger = document.activeElement; await nextTick(); lightbox.value?.querySelector('button')?.focus(); }
    else galleryTrigger?.focus?.();
});
const vehicleSchema = computed(() => ({ '@context': 'https://schema.org', '@type': 'Vehicle', name: props.vehicle.name, image: gallery.value.map((image) => image.url), vehicleIdentificationNumber: props.vehicle.vin || undefined, mileageFromOdometer: props.vehicle.mileage ? { '@type': 'QuantitativeValue', value: String(props.vehicle.mileage).replace(/[^\d]/g, ''), unitCode: 'SMI' } : undefined, offers: props.vehicle.raw_price ? { '@type': 'Offer', price: props.vehicle.raw_price, priceCurrency: 'USD', availability: 'https://schema.org/InStock', seller: dealerSchema(site.value) } : undefined }));
const handleMetaReady = () => trackVehicleView(props.vehicle);
watch(() => props.vehicle.id, () => { activeIndex.value = 0; handleMetaReady(); }, { flush: 'post' });
if (typeof window !== 'undefined') window.addEventListener('meta-pixel-ready', handleMetaReady);
onMounted(() => { window.addEventListener('keydown', handleKeydown); handleMetaReady(); }); onBeforeUnmount(() => { window.removeEventListener('keydown', handleKeydown); window.removeEventListener('meta-pixel-ready', handleMetaReady); document.body.style.overflow = ''; });
</script>

<template>
    <SeoHead :title="vehicle.seo_title || `${vehicle.name} for Sale in ${cityState}`" :description="vehicle.seo_description || vehicle.short_description || `${vehicle.name} available from ${dealer} in ${cityState}. View price, mileage, photos, and specifications.`" :image="vehicle.main_image" type="product" :schema="vehicleSchema" />
    <section class="vehicle-breadcrumbs"><div class="site-container py-6"><nav class="flex flex-wrap gap-2 text-xs font-bold text-text-muted" aria-label="Breadcrumb"><Link href="/" class="transition hover:text-brand">Home</Link><span>/</span><Link href="/inventory" class="transition hover:text-brand">Inventory</Link><span>/</span><span class="truncate">{{ vehicle.name }}</span></nav></div></section>
    <section class="vehicle-page"><div class="site-container grid gap-10 py-8 lg:grid-cols-[340px_minmax(0,1fr)] lg:gap-14 lg:py-12">
        <aside class="vehicle-summary order-2 lg:order-1 lg:sticky lg:top-28 lg:self-start"><div class="vehicle-summary-panel"><p class="eyebrow">Available now</p><p class="mt-4 text-xs font-bold uppercase tracking-[.16em] text-text-muted">{{ vehicle.year }} · {{ vehicle.make || 'Pre-owned' }}</p><h1 class="mt-2 text-3xl font-bold leading-tight tracking-[-.05em]">{{ vehicle.name }}</h1><div class="mt-7 border-t border-border pt-6"><p class="text-[10px] font-bold uppercase tracking-[.16em] text-text-muted">Asking price</p><p class="mt-2 font-display text-4xl font-bold tracking-[-.06em] text-ink">{{ vehicle.price }}</p></div><dl v-if="keySpecs.length" class="vehicle-key-specs mt-7"><div v-for="([label, value]) in keySpecs" :key="label"><dt>{{ label }}</dt><dd>{{ value }}</dd></div></dl><button class="btn-primary mt-7 w-full" @click="openInquiry">Ask About This Vehicle <Icon name="arrow-right" /></button><a :href="`tel:${site.phone_tel}`" class="btn-secondary mt-3 w-full"><Icon name="phone" />Call {{ site.phone }}</a><div class="mt-6 grid gap-3 border-t border-border pt-5"><Link href="/trade-in" class="vehicle-action-link">Sell or trade a vehicle <Icon name="arrow-right" /></Link><Link href="/warranty" class="vehicle-action-link">{{ site.warranty_title }} <Icon name="arrow-right" /></Link><Link href="/guarantee" class="vehicle-action-link">{{ site.guarantee_title }} <Icon name="arrow-right" /></Link><Link href="/nationwide-delivery" class="vehicle-action-link">Delivery information <Icon name="arrow-right" /></Link></div></div></aside>
        <div class="order-1 min-w-0 lg:order-2"><div class="vehicle-gallery"><div class="relative aspect-[16/10] overflow-hidden rounded-[var(--radius-card)] border border-border bg-surface-muted"><button v-if="activeImage" class="h-full w-full" aria-label="Open vehicle photo gallery" @click="lightboxOpen = true"><img :src="activeImage.url" :alt="activeImage.alt" width="1200" height="750" class="h-full w-full object-cover"></button><div v-else class="grid h-full place-items-center text-xs font-bold uppercase tracking-[.2em] text-text-muted">Image coming soon</div><div v-if="gallery.length > 1" class="absolute bottom-4 right-4 flex gap-2"><button class="gallery-control" aria-label="Previous image" @click="previous"><Icon name="arrow-left" /></button><button class="gallery-control" aria-label="Next image" @click="next"><Icon name="arrow-right" /></button></div></div><div v-if="gallery.length > 1" class="mt-3 flex gap-3 overflow-x-auto pb-2"><button v-for="(image, index) in gallery" :key="image.url" class="gallery-thumbnail" :class="index === activeIndex ? 'is-active' : ''" :aria-label="`View image ${index + 1}`" @click="activeIndex = index"><img :src="image.url" :alt="image.alt" width="112" height="80" loading="lazy" class="h-full w-full object-cover"></button></div></div>
            <div class="vehicle-overview"><p class="eyebrow">Vehicle overview</p><h2 class="mt-3 text-4xl font-bold tracking-[-.05em] sm:text-5xl">{{ vehicle.name }}</h2><p v-if="vehicle.short_description" class="mt-5 max-w-3xl text-lg leading-8 text-text-muted">{{ vehicle.short_description }}</p></div>
            <div class="vehicle-content-section"><h2 class="text-3xl font-bold">Specifications</h2><dl class="vehicle-spec-grid mt-7"><div v-for="([label, value]) in specs" :key="label"><dt>{{ label }}</dt><dd>{{ value }}</dd></div></dl></div>
            <div v-if="vehicle.description_html" class="vehicle-content-section"><h2 class="text-3xl font-bold">About this vehicle</h2><div class="vehicle-description" v-html="vehicle.description_html"></div></div><div v-if="vehicle.features?.length" class="vehicle-content-section"><h2 class="text-3xl font-bold">Highlights</h2><ul class="mt-6 grid gap-3 sm:grid-cols-2"><li v-for="feature in vehicle.features" :key="typeof feature === 'string' ? feature : feature.label || feature.name" class="vehicle-feature">{{ typeof feature === 'string' ? feature : feature.label || feature.name }}</li></ul></div>
            <div class="vehicle-next-steps"><div><p class="eyebrow">Your next step</p><h2 class="mt-3 text-3xl font-bold">Ready to talk about this vehicle?</h2><p class="mt-3 max-w-xl leading-7 text-white/70">Ask about availability, arrange a conversation, or share the details you want to know.</p></div><button class="btn-light" @click="openInquiry">Ask About This Vehicle <Icon name="arrow-right" /></button></div>
        </div>
    </div></section>
    <section v-if="relatedVehicles.length" class="site-section border-t border-border bg-surface-muted"><div class="site-container"><div class="section-header"><div><p class="eyebrow">Keep looking</p><h2 class="mt-4 heading-lg">More vehicles to consider.</h2></div><Link href="/inventory" class="btn-secondary">View all <Icon name="arrow-right" /></Link></div><div class="grid gap-5 md:grid-cols-3"><VehicleCard v-for="related in relatedVehicles" :key="related.id" :vehicle="related" /></div></div></section>
    <section class="site-section bg-white"><div class="site-container grid gap-10 lg:grid-cols-[.7fr_1.3fr]"><div><p class="eyebrow">Vehicle questions</p><h2 class="mt-4 heading-lg">Before you make the trip.</h2></div><div class="border-t border-border"><details v-for="faq in vehicleFaq" :key="faq[0]" class="border-b border-border py-5"><summary class="cursor-pointer list-none pr-8 text-lg font-semibold">{{ faq[0] }}</summary><p class="mt-3 max-w-2xl leading-7 text-text-muted">{{ faq[1] }}</p></details></div></div></section>
    <div v-if="lightboxOpen" ref="lightbox" class="vehicle-lightbox" role="dialog" aria-modal="true" aria-label="Vehicle photo gallery" @click.self="lightboxOpen = false"><button class="lightbox-close" aria-label="Close gallery" @click="lightboxOpen = false">×</button><button v-if="gallery.length > 1" class="lightbox-control left-5" aria-label="Previous image" @click="previous"><Icon name="arrow-left" /></button><img v-if="activeImage" :src="activeImage.url" :alt="activeImage.alt" class="max-h-[85vh] max-w-full object-contain"><button v-if="gallery.length > 1" class="lightbox-control right-5" aria-label="Next image" @click="next"><Icon name="arrow-right" /></button></div>
</template>
