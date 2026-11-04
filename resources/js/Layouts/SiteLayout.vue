<script setup>
import {Link, usePage} from '@inertiajs/vue3';
import {computed, nextTick, onBeforeUnmount, onMounted, provide, ref, watch} from 'vue';
import CookieConsentBanner from '@/Components/CookieConsentBanner.vue';
import ContactModal from '@/Components/ContactModal.vue';
import Icon from '@/Components/Icon.vue';
import {trackContactFormOpen, trackLead, trackPageView, trackPhoneLead} from '@/Services/metaTracking';

const page = usePage();
const consentDocumentView = typeof window !== 'undefined' && window.self !== window.top
    && new URLSearchParams(window.location.search).has('consent-view')
    && ['/privacy-policy', '/cookie-policy', '/terms'].includes(window.location.pathname);
const handleConsentViewEscape = (event) => {
    if (consentDocumentView && event.key === 'Escape') window.parent.postMessage('msm-consent-legal-close', window.location.origin);
};
const site = computed(() => page.props.site || {});
const contactOpen = ref(false);
const contactContext = ref({source: 'contact'});
const openContactModal = (context = {}) => {
    contactContext.value = {...context, page_type: context.page_type || page.component};
    contactOpen.value = true;
    trackContactFormOpen(contactContext.value);
};
provide('openContactModal', openContactModal);
const openStickyContact = () => {
    const vehicle = page.component === 'Inventory/Show' ? page.props.vehicle : null;
    openContactModal(vehicle ? {source: 'vehicle_sticky', vehicle} : {source: 'mobile_sticky'});
};
const mobileMenuOpen = ref(false);
const menuButton = ref(null);
const menuPanel = ref(null);
const successFlash = computed(() => page.props.flash?.success || '');
const errorFlash = computed(() => page.props.flash?.error || '');
const showSuccessFlash = ref(false);
const showErrorFlash = ref(false);
let flashTimeout;

const primaryNav = [
    {label: 'Home', href: '/'},
    {label: 'Inventory', href: '/inventory'},
    {label: 'Delivery', href: '/nationwide-delivery'},
    {label: 'Guarantee', href: '/guarantee'},
    {label: 'Warranty', href: '/warranty'},
    {label: 'About Us', href: '/about'},
    {label: 'Contact', href: '/contact'},
];
const footerGroups = [
    {label: 'Inventory', links: [primaryNav[1], primaryNav[2], primaryNav[3], primaryNav[4], {label: 'Value Your Trade', href: '/trade-in'}]},
    {label: 'Company', links: [primaryNav[5], primaryNav[6]]},
];
const logoUrl = computed(() => site.value.logo || '/images/brand/danos-209-logo.svg');
const compactLogoUrl = logoUrl;
const isActive = (href) => {
    const path = page.url.split('?')[0];
    return href === '/' ? path === '/' : path === href || path.startsWith(`${href}/`);
};
const closeMenu = async () => {
    if (!mobileMenuOpen.value) return;
    mobileMenuOpen.value = false;
    await nextTick();
    menuButton.value?.focus();
};
const toggleMenu = async () => {
    if (mobileMenuOpen.value) { closeMenu(); return; }
    mobileMenuOpen.value = true;
    if (mobileMenuOpen.value) {
        await nextTick();
        menuPanel.value?.querySelector('a,button')?.focus();
    }
};
const handleKeydown = (event) => {
    if (!mobileMenuOpen.value) return;
    if (event.key === 'Escape') {
        closeMenu();
        menuButton.value?.focus();
        return;
    }
    if (event.key !== 'Tab') return;
    const focusable = [...(menuPanel.value?.querySelectorAll('a[href], button:not([disabled])') || [])];
    if (!focusable.length) return;
    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
    }
    if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
    }
};
const handleTrackedClick = (event) => {
    if (consentDocumentView) {
        const legalLink = event.target.closest?.('a[href="/privacy-policy"], a[href="/cookie-policy"], a[href="/terms"]');
        if (legalLink) {
            event.preventDefault();
            window.location.assign(`${legalLink.getAttribute('href')}?consent-view=1`);
            return;
        }
    }
    const contactLink = event.target.closest?.('a[href^="/contact?"]');
    if (contactLink) {
        event.preventDefault();
        openContactModal({source: 'contact', subject: new URL(contactLink.href).searchParams.get('subject') || ''});
        return;
    }
    const link = event.target.closest?.('a[href^="tel:"]');
    if (!link) return;
    const source = link.dataset.trackSource || (link.closest('.contact-modal') ? 'contact_modal' : link.closest('.mobile-action-bar') ? 'mobile_sticky' : page.component === 'Inventory/Show' ? 'vehicle' : link.closest('footer') ? 'footer' : link.closest('#mobile-navigation') ? 'mobile_menu' : 'header');
    trackPhoneLead(source);
};
const openCookieSettings = () => window.dispatchEvent(new CustomEvent('open-cookie-settings'));

watch(mobileMenuOpen, (open) => {
    document.body.style.overflow = open || contactOpen.value ? 'hidden' : '';
});
watch(() => page.url, closeMenu);
watch(() => [successFlash.value, errorFlash.value], () => {
    showSuccessFlash.value = Boolean(successFlash.value) && !contactOpen.value && !['BuyerInformation', 'TradeIn'].includes(page.component);
    showErrorFlash.value = Boolean(errorFlash.value);
    clearTimeout(flashTimeout);
    if (showSuccessFlash.value || showErrorFlash.value) flashTimeout = setTimeout(() => {
        showSuccessFlash.value = false;
        showErrorFlash.value = false;
    }, 5000);
}, {immediate: true});
const sendMetaLead = (event) => trackLead(event);
const handleMetaPixelReady = () => {
    trackPageView();
    sendMetaLead(page.props.flash?.meta_event);
};
if (typeof window !== 'undefined') window.addEventListener('meta-pixel-ready', handleMetaPixelReady);
watch(() => page.url, () => trackPageView());
watch(() => page.props.flash?.meta_event, sendMetaLead, {immediate: true});
onBeforeUnmount(() => {
    document.body.style.overflow = '';
    clearTimeout(flashTimeout);
    window.removeEventListener('meta-pixel-ready', handleMetaPixelReady);
});
onMounted(() => {
    document.addEventListener('click', handleTrackedClick, true);
    if (consentDocumentView) window.addEventListener('keydown', handleConsentViewEscape);
});
onBeforeUnmount(() => {
    document.removeEventListener('click', handleTrackedClick, true);
    window.removeEventListener('keydown', handleConsentViewEscape);
});
</script>

<template>
    <div class="min-h-screen bg-surface-muted text-text" :class="{ 'consent-document-view': consentDocumentView }"
         @keydown="handleKeydown">
        <header v-if="!consentDocumentView" :inert="mobileMenuOpen || contactOpen" class="site-header sticky top-0 z-40 bg-ink text-white">
            <div class="border-b border-white/10 bg-ink-deep">
                <div
                    class="site-container flex min-h-9 items-center justify-between gap-4 py-1.5 text-[11px] font-semibold tracking-wide text-white/75">
                    <div class="flex flex-wrap items-center gap-x-5 gap-y-1">
                        <a :href="`tel:${site.phone_tel}`" class="inline-flex items-center gap-2 hover:text-white"
                           data-track-source="top_bar">
                            <Icon name="phone"/>
                            {{ site.phone }}</a>
                        <a :href="`mailto:${site.email}`" class="inline-flex items-center gap-2 hover:text-white">
                            <Icon name="mail"/>
                            {{ site.email }}</a>
                    </div>
                    <span class="hidden items-center gap-2 md:inline-flex"><Icon name="pin"/>{{ site.city }}, {{ site.state }}</span>
                </div>
            </div>
            <div class="site-container flex min-h-[70px] items-center justify-between gap-4 lg:min-h-[82px]">
                <Link href="/" class="group shrink-0" :aria-label="`${site.name} home`">
                    <img :src="compactLogoUrl" :alt="site.name" width="280" height="64"
                         class="h-10 w-auto transition group-hover:opacity-80 sm:hidden">
                    <img :src="logoUrl" :alt="site.name" width="280" height="64"
                         class="hidden h-10 w-auto transition group-hover:opacity-80 sm:block xl:h-11">
                </Link>
                <nav class="hidden items-center gap-1 xl:flex" aria-label="Primary navigation">
                    <Link v-for="item in primaryNav" :key="item.href" :href="item.href"
                          :aria-current="isActive(item.href) ? 'page' : undefined" class="header-nav-link"
                          :class="isActive(item.href) ? 'is-active' : ''">{{ item.label }}
                    </Link>
                </nav>
                <div class="flex items-center gap-2">
                    <a :href="`tel:${site.phone_tel}`" class="header-call hidden xl:inline-flex"
                       data-track-source="header">
                        <Icon name="phone"/>
                        Call Now</a>
                    <a :href="`tel:${site.phone_tel}`" class="header-mobile-call xl:hidden"
                       :aria-label="`Call ${site.name}`" data-track-source="header_mobile">
                        <Icon name="phone"/>
                    </a>
                    <button ref="menuButton" type="button" class="menu-trigger xl:hidden"
                            :aria-expanded="mobileMenuOpen" aria-controls="mobile-navigation"
                            :aria-label="mobileMenuOpen ? 'Close menu' : 'Open menu'" @click="toggleMenu"><span
                        class="menu-lines" aria-hidden="true"><i></i><i></i></span></button>
                </div>
            </div>

        </header>

        <Transition enter-active-class="transition duration-300" enter-from-class="opacity-0"
                    leave-active-class="transition duration-200" leave-to-class="opacity-0">
            <div v-if="mobileMenuOpen" class="fixed inset-0 z-50 bg-ink/60" @click.self="closeMenu">
                <aside id="mobile-navigation" ref="menuPanel"
                       class="ml-auto flex h-full w-[min(92vw,460px)] flex-col overflow-y-auto bg-surface-muted p-6 shadow-2xl"
                       role="dialog" aria-modal="true" aria-label="Main navigation">
                    <div class="flex items-center justify-between border-b border-border pb-6"><span
                        class="text-sm font-bold">{{ site.name }}</span>
                        <button type="button" class="text-2xl" aria-label="Close menu" @click="closeMenu">×</button>
                    </div>
                    <nav class="mt-6 grid" aria-label="Primary navigation">
                        <Link v-for="(item, index) in primaryNav" :key="item.href" :href="item.href"
                              :aria-current="isActive(item.href) ? 'page' : undefined"
                              class="flex items-center justify-between border-b border-border py-5 text-2xl font-bold"
                              :class="isActive(item.href) ? 'text-brand' : ''"><span><small
                            class="mr-3 text-xs font-bold tracking-widest text-brand">0{{
                                index + 1
                            }}</small>{{ item.label }}</span>
                            <Icon name="arrow-right"/>
                        </Link>
                    </nav>
                    <button type="button" class="btn-secondary mt-7"
                            @click="openContactModal({ source: 'header' }); closeMenu()">Contact Us
                    </button>
                    <Link href="/inventory" class="btn-primary mt-3">Browse inventory
                        <Icon name="arrow-right"/>
                    </Link>
                    <div class="mt-auto border-t border-border pt-6 text-sm"><a :href="`tel:${site.phone_tel}`"
                                                                                class="flex items-center gap-2 font-bold sm:hidden">
                        <Icon name="phone"/>
                        {{ site.phone }}</a><a v-if="site.maps_url" :href="site.maps_url" target="_blank" rel="noopener"
                                               class="mt-4 flex items-start gap-2 leading-6 text-text-muted">
                        <Icon name="pin"/>
                        Get directions</a><a v-if="site.email" :href="`mailto:${site.email}`"
                                             class="mt-4 block break-all text-text-muted sm:mt-0">{{ site.email }}</a>
                        <p v-if="site.business_hours" class="mt-4 text-text-muted sm:mt-2">{{ site.business_hours }}</p>
                    </div>
                </aside>
            </div>
        </Transition>

        <div class="pointer-events-none fixed right-5 top-24 z-[60] w-[calc(100%-2.5rem)] max-w-md space-y-3"
             aria-live="polite">
            <div v-if="showSuccessFlash && successFlash"
                 class="pointer-events-auto border-l-4 border-emerald-600 bg-ink px-5 py-4 text-sm text-white shadow-xl">
                <div class="flex gap-3"><span>✓</span>
                    <p class="flex-1">{{ successFlash }}</p>
                    <button aria-label="Dismiss" @click="showSuccessFlash = false">×</button>
                </div>
            </div>
            <div v-if="showErrorFlash && errorFlash"
                 class="pointer-events-auto border-l-4 border-brand bg-ink px-5 py-4 text-sm text-white shadow-xl">
                <div class="flex gap-3"><span>!</span>
                    <p class="flex-1">{{ errorFlash }}</p>
                    <button aria-label="Dismiss" @click="showErrorFlash = false">×</button>
                </div>
            </div>
        </div>
        <main :inert="mobileMenuOpen || contactOpen">
            <slot/>
        </main>

        <footer :inert="mobileMenuOpen || contactOpen" v-if="!consentDocumentView" class="text-white">
            <div class="footer-main">
                <div class="site-container py-16 lg:py-24">
                    <div class="grid gap-12 pb-14 lg:grid-cols-[1.2fr_1fr_.8fr]">
                        <div><img :src="logoUrl" :alt="site.name" width="280" height="64" class="h-10 w-auto">
                            <h3 class="mt-5 max-w-lg text-2xl font-bold leading-[.94] tracking-[-.06em] sm:text-4xl">A
                                better way to start your next vehicle search.</h3>
                            <div class="mt-8 flex flex-wrap gap-3">
                                <Link href="/inventory" class="btn-primary">Browse inventory
                                    <Icon name="arrow-right"/>
                                </Link>
                                <a :href="`tel:${site.phone_tel}`" class="btn-light">
                                    <Icon name="phone"/>
                                    Call us</a></div>
                        </div>
                        <div class="grid grid-cols-2 gap-7">
                            <div v-for="group in footerGroups" :key="group.label">
                                <p class="text-xs font-bold uppercase tracking-widest text-white/65">{{ group.label }}</p>
                                <nav :aria-label="`Footer ${group.label}`" class="mt-5 grid gap-4 text-sm font-semibold">
                                    <Link v-for="item in group.links" :key="item.href" :href="item.href" class="hover:text-brand-light">{{ item.label }}</Link>
                                </nav>
                            </div>
                        </div>
                        <div><p class="text-[10px] font-bold uppercase tracking-[.2em] text-white/45">Visit us</p><a
                            v-if="site.maps_url" :href="site.maps_url" target="_blank" rel="noopener"
                            class="mt-5 flex items-start gap-2 text-sm font-semibold leading-6">
                            <Icon name="pin" class="mt-0.5 shrink-0"/>
                            {{ site.address }}</a>
                            <p v-else class="mt-5 text-sm font-semibold leading-6">{{ site.address }}</p>
                            <p v-if="site.business_hours" class="mt-4 text-sm text-white/60">{{
                                    site.business_hours
                                }}</p><a
                                :href="`tel:${site.phone_tel}`" class="mt-4 block text-sm text-white/75">{{
                                    site.phone
                                }}</a><a v-if="site.email" :href="`mailto:${site.email}`"
                                         class="mt-2 block break-all text-sm text-white/75">{{ site.email }}</a></div>
                    </div>
                </div>
            </div>
            <div class="footer-bottom">
                <div
                    class="site-container flex flex-col gap-4 py-5 text-[11px] text-white/50 sm:flex-row sm:items-center sm:justify-between">
                    <p>©
                        {{ new Date().getFullYear() }} {{ site.name }}. All rights reserved.</p>
                    <div class="flex flex-wrap gap-5">
                        <Link href="/privacy-policy">Privacy Policy</Link>
                        <Link href="/cookie-policy">Cookie Policy</Link>
                        <Link href="/terms">Terms of Service</Link>
                        <button type="button" class="transition hover:text-white" @click="openCookieSettings">Cookie
                            Settings
                        </button>
                        <a href="/sitemap.xml">Sitemap</a></div>
                </div>
            </div>
        </footer>
        <CookieConsentBanner v-if="!consentDocumentView"/>
        <div v-if="!consentDocumentView" :inert="mobileMenuOpen || contactOpen" class="mobile-action-bar"><a :href="`tel:${site.phone_tel}`" class="btn-dark">
            <Icon name="phone"/>
            Call</a>
            <button type="button" class="btn-primary" @click="openStickyContact">{{ page.component === 'Inventory/Show' ? 'Ask' : 'Contact' }}
            </button>
        </div>
        <ContactModal v-if="!consentDocumentView" :open="contactOpen" :context="contactContext"
                      @close="contactOpen = false"/>
    </div>
</template>
