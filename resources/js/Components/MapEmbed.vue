<script setup>
defineProps({ src: { type: String, required: true }, title: { type: String, required: true } });
</script>

<template>
    <div class="site-map">
        <iframe :src="src" :title="title" loading="eager" referrerpolicy="no-referrer-when-downgrade"></iframe>
    </div>
</template>
