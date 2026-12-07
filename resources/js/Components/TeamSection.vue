<script setup>
import { Link, usePage } from '@inertiajs/vue3';
import { computed } from 'vue';
import Icon from '@/Components/Icon.vue';

defineProps({
    members: { type: Array, default: () => [] },
    showCta: { type: Boolean, default: false },
    showHeading: { type: Boolean, default: true },
});
const site = computed(() => usePage().props.site || {});
</script>

<template>
    <section v-if="members.length" class="site-section team-section" :class="{ 'team-portraits': !showHeading }" :aria-labelledby="showHeading ? 'team-heading' : undefined">
        <div class="site-container">
            <div v-if="showHeading" class="dealer-section-head team-section-head">
                <div>
                    <p class="dealer-kicker">Dealership staff</p>
                    <h2 id="team-heading">Meet the {{ site.short_name }} team</h2>
                </div>
                <p class="team-section-intro">Connect with the team at {{ site.address }} by phone or online inquiry.</p>
            </div>

            <p v-if="site.team_demo" class="team-demo-disclaimer">Illustrative team profiles for design review. Names, roles, and portraits are not confirmed Regal Motors staff.</p>
            <div class="team-grid">
                <article v-for="(member, index) in members" :key="member.name" class="team-card">
                    <div class="team-card-photo">
                        <img
                            :src="member.image"
                            :alt="`${member.name}, ${member.role} at ${site.name}`"
                            width="640"
                            height="800"
                            sizes="(max-width: 639px) calc(100vw - 28px), (max-width: 1024px) 46vw, 292px"
                            :loading="index === 0 ? 'eager' : 'lazy'"
                            :fetchpriority="index === 0 ? 'high' : undefined"
                            decoding="async"
                        >
                    </div>
                    <div class="team-card-body">
                        <p class="team-card-role">{{ member.role }}</p>
                        <component :is="showHeading ? 'h3' : 'h2'" class="team-card-name">{{ member.name }}</component>
                        <p v-if="member.bio" class="team-card-bio">{{ member.bio }}</p>
                    </div>
                </article>
            </div>

            <div v-if="showCta" class="team-cta-banner">
                <div>
                    <p class="eyebrow">Talk with our staff</p>
                    <h3>Have a question about a vehicle on our lot?</h3>
                    <p>Explore our current pre-owned inventory or contact the {{ site.short_name }} team in {{ site.city }} today.</p>
                </div>
                <div class="button-row">
                    <Link href="/inventory" class="btn-primary">Browse Inventory <Icon name="arrow-right" /></Link>
                    <a :href="`tel:${site.phone_tel}`" class="btn-outline-light" data-track-source="team"><Icon name="phone" /> {{ site.phone }}</a>
                </div>
            </div>
        </div>
    </section>
</template>
