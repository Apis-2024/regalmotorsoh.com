<script setup>
import {nextTick, onBeforeUnmount, ref, watch} from 'vue';
import {usePage} from '@inertiajs/vue3';
import {useLeadForm, newSubmissionId} from '@/Composables/useLeadForm';
import {computed} from 'vue';
import Icon from '@/Components/Icon.vue';
import LeadFormProtection from '@/Components/LeadFormProtection.vue';
import TradeInForm from '@/Components/TradeInForm.vue';

const props = defineProps({open: Boolean, context: {type: Object, default: () => ({})}});
const site = computed(() => usePage().props.site || {});
const emit = defineEmits(['close']);
const dialog = ref(null);
const closeButton = ref(null);
const successHeading = ref(null);
const submissionError = ref(null);
const previousFocus = ref(null);
const success = ref(false);
const tradeProcessing = ref(false);
const isTradeIn = computed(() => props.context.type === 'trade-in');
const processing = computed(() => form.processing || tradeProcessing.value);
const form = useLeadForm({
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    message: '',
    vehicle_id: null,
    source: 'contact',
    subject: '',
    vehicle_interest: '',
    vehicle_reference: ''
});
const close = () => { if (!processing.value) emit('close'); };
const hasDraft = computed(() => ['first_name', 'last_name', 'email', 'phone', 'message'].some((key) => Boolean(form[key])));
const closeBackdrop = () => { if (!isTradeIn.value && !hasDraft.value && !processing.value) close(); };
let draftContext = null;
const focusable = () => [...(dialog.value?.querySelectorAll('button, input, select, textarea, [href]') || [])].filter((node) => !node.disabled && node.tabIndex >= 0 && node.getClientRects().length);
const keydown = (event) => {
    if (!props.open) return;
    if (event.key === 'Escape' && !processing.value) {
        event.preventDefault();
        close();
    }
    if (event.key === 'Tab') {
        const items = focusable();
        if (items.length && event.shiftKey && document.activeElement === items[0]) {
            event.preventDefault();
            items.at(-1).focus();
        } else if (items.length && !event.shiftKey && document.activeElement === items.at(-1)) {
            event.preventDefault();
            items[0].focus();
        }
    }
};
watch(() => [props.open, props.context], async ([open]) => {
    if (open) {
        previousFocus.value = document.activeElement;
        success.value = false;
        const contextKey = `${props.context?.type || ''}:${props.context?.vehicle?.id || ''}:${props.context?.subject || ''}`;
        if (contextKey !== draftContext) {
            form.reset();
            form.submission_id = newSubmissionId();
            form.clearErrors();
            draftContext = contextKey;
        }
        form.vehicle_id = props.context?.vehicle?.id || null;
        form.subject = props.context?.subject || '';
        form.source = props.context?.source || 'contact';
        document.body.style.overflow = 'hidden';
        await nextTick();
        closeButton.value?.focus();
    } else {
        document.body.style.overflow = '';
        previousFocus.value?.focus?.();
    }
}, {deep: true});
const submit = () => form.post('/contact', {
    preserveScroll: true,
    onError: async () => {
        await nextTick();
        submissionError.value?.focusError();
    },
    onSuccess: async () => {
        success.value = true;
        draftContext = null;
        await nextTick();
        successHeading.value?.focus();
    }
});
onBeforeUnmount(() => {
    document.body.style.overflow = '';
});
</script>

<template>
    <Teleport to="body">
        <div v-if="open" class="contact-modal-backdrop" @click.self="closeBackdrop" @keydown="keydown">
            <section ref="dialog" class="contact-modal" role="dialog" aria-modal="true"
                     aria-labelledby="contact-modal-title">
                <header class="flex items-start justify-between gap-4 border-b border-border p-5 sm:p-7">
                    <div><p class="eyebrow">
                        {{ context.vehicle ? 'Vehicle inquiry' : `${site.name} · ${site.city}, ${site.state}` }}</p>
                        <h2 id="contact-modal-title" class="mt-2 text-2xl font-bold">
                            {{ isTradeIn ? 'Trade-In Request' : context.vehicle ? 'Ask About This Vehicle' : (context.subject || 'Contact Us') }}</h2>
                        <p v-if="context.vehicle" class="mt-2 text-sm text-text-muted">Interested in:
                            {{ context.vehicle.name }}</p>
                        <p v-if="context.vehicle?.stock_number" class="mt-1 text-sm font-semibold">Stock # {{ context.vehicle.stock_number }}</p></div>
                    <button ref="closeButton" :disabled="processing" type="button" class="icon-close shrink-0" aria-label="Close contact form"
                            @click="close">×
                    </button>
                </header>
                <div v-if="isTradeIn" class="p-5 sm:p-7"><TradeInForm @processing="tradeProcessing = $event" /></div>
                <div v-else-if="success" class="p-6 sm:p-8" role="status"><p class="eyebrow">Request received</p>
                    <h3 ref="successHeading" tabindex="-1" class="mt-2 text-xl font-bold">Thanks for reaching out.</h3>
                    <p class="mt-2 text-sm leading-6 text-text-muted">Our team will review your message and contact you
                        soon.</p>
                    <button type="button" class="btn-primary mt-6" @click="close">Done</button>
                </div>
                <form v-else class="grid gap-4 p-5 sm:p-7" @submit.prevent="submit">
                    <div v-if="context.vehicle?.main_image" class="flex items-center gap-4 rounded-lg bg-surface-muted p-3">
                        <img :src="context.vehicle.main_image" :alt="context.vehicle.name" width="96" height="64" class="h-16 w-24 rounded object-cover">
                        <p class="text-sm font-semibold">{{ context.vehicle.year }} {{ context.vehicle.make }} {{ context.vehicle.model }}</p>
                    </div>
                    <LeadFormProtection ref="submissionError" :form="form"/>
                    <div class="grid gap-4 sm:grid-cols-2"><label><span class="form-label">First name *</span><input
                        v-model="form.first_name" required autocomplete="given-name" class="form-input-dark">
                        <p v-if="form.errors.first_name" class="form-error">{{ form.errors.first_name }}</p>
                    </label><label><span class="form-label">Last name</span><input v-model="form.last_name"
                                                                                   autocomplete="family-name"
                                                                                   class="form-input-dark">
                        <p v-if="form.errors.last_name" class="form-error">{{ form.errors.last_name }}</p>
                    </label><label><span class="form-label">Phone *</span><input v-model="form.phone" required
                                                                                 type="tel" autocomplete="tel"
                                                                                 class="form-input-dark">
                        <p v-if="form.errors.phone" class="form-error">{{ form.errors.phone }}</p></label><label><span
                        class="form-label">Email</span><input v-model="form.email" type="email" autocomplete="email"
                                                              class="form-input-dark">
                        <p v-if="form.errors.email" class="form-error">{{ form.errors.email }}</p></label></div>
                    <div v-if="context.vehicleFields" class="grid gap-4 sm:grid-cols-2">
                        <label><span class="form-label">Vehicle of interest</span><input v-model="form.vehicle_interest" maxlength="255" class="form-input-dark"><p v-if="form.errors.vehicle_interest" class="form-error">{{ form.errors.vehicle_interest }}</p></label>
                        <label><span class="form-label">Stock number / VIN, if known</span><input v-model="form.vehicle_reference" maxlength="255" class="form-input-dark"><p v-if="form.errors.vehicle_reference" class="form-error">{{ form.errors.vehicle_reference }}</p></label>
                    </div>
                    <label><span class="form-label">How can we help?</span><textarea v-model="form.message" rows="4" maxlength="5000"
                                                                                     class="form-input-dark"/>
                        <p v-if="form.errors.message" class="form-error">{{ form.errors.message }}</p></label>
                    <button class="btn-primary w-full" :disabled="form.processing">
                        {{ form.processing ? 'Sending…' : 'Send message' }}
                        <Icon name="send"/>
                    </button>
                    <p class="text-center text-xs leading-5 text-text-muted">How we handle your information: <a
                        href="/privacy-policy" target="_blank" rel="noopener"
                        class="font-semibold text-ink underline underline-offset-4">Privacy Policy</a>.</p>
                    <a :href="`tel:${site.phone_tel}`" class="text-center text-sm font-semibold text-ink">Or call
                        {{ site.phone }}</a>
                </form>
            </section>
        </div>
    </Teleport>
</template>
