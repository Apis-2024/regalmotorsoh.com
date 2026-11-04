<script setup>
import {computed, reactive, watch} from 'vue';
import {router} from '@inertiajs/vue3';
const props = defineProps({options: {type: Object, default: () => ({})}});
const form = reactive({make: '', model: '', price_max: '', year_from: ''});
const models = computed(() => (props.options.models || []).filter(m => !form.make || m.make_slug === form.make));
watch(() => form.make, () => { form.model = ''; });
const search = () => router.get('/inventory', Object.fromEntries(Object.entries(form).filter(([,v]) => v !== '')));
</script>
<template><form class="inventory-search" @submit.prevent="search"><div class="search-heading"><span class="eyebrow">Find your fit</span><h2>Start with what matters.</h2></div><label>Make<select v-model="form.make"><option value="">All makes</option><option v-for="m in options.makes" :key="m.slug" :value="m.slug">{{ m.name }}</option></select></label><label>Model<select v-model="form.model"><option value="">All models</option><option v-for="m in models" :key="m.slug" :value="m.slug">{{ m.name }}</option></select></label><label>Budget<select v-model="form.price_max"><option value="">Any price</option><option v-for="p in [15000,25000,35000,50000]" :key="p" :value="p">Up to ${{ p.toLocaleString('en-US') }}</option></select></label><label>Year from<input v-model="form.year_from" type="number" min="1900" :max="new Date().getFullYear()+1" placeholder="Any year"></label><button class="btn-primary">Search inventory ↗</button></form></template>
