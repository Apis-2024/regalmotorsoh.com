<script setup>
import {ref} from 'vue';
defineProps({ form: { type: Object, required: true } });
const error = ref(null);
defineExpose({focusError: () => error.value?.focus()});
</script>

<template>
    <label class="hidden" aria-hidden="true">Leave this empty<input v-model="form.website" name="website" tabindex="-1" autocomplete="off"></label>
    <p v-if="(form.errors.submission || form.errors.submission_id || form.errors.website || form.errors.vehicle_id || form.errors.source)" ref="error" role="alert" tabindex="-1" class="form-error">{{ form.errors.submission || form.errors.submission_id || form.errors.website || form.errors.vehicle_id || form.errors.source }}</p>
</template>
