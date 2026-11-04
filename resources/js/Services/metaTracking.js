import { hasMarketingConsent } from './privacyConsent.js';
import { isMetaPixelReady } from './metaPixel.js';

const ready = () => isMetaPixelReady() && hasMarketingConsent();
const uuid = () => globalThis.crypto.randomUUID();
const sentLeadIds = new Set();
let pageKey = '';
let searchKey = '';
let searchTime = 0;
let vehicleKey = '';

export const trackPageView = () => {
    if (!ready()) return;
    const key = location.pathname + location.search;
    if (key === pageKey) return;
    pageKey = key;
    vehicleKey = '';
    window.fbq('track', 'PageView', {}, { eventID: uuid() });
};
// Form opens and phone clicks are not confirmed conversions in the customer specification.
export const trackContactFormOpen = () => {};
export const trackPhoneLead = () => {};
export const trackLead = (event) => {
    if (!ready() || !event?.marketing_consent_at_event || !event?.event_id || sentLeadIds.has(event.event_id)) return;
    const key = `meta-lead:${event.event_id}`;
    try { if (sessionStorage.getItem(key)) return; } catch { /* memory fallback */ }
    sentLeadIds.add(event.event_id);
    try { sessionStorage.setItem(key, '1'); } catch { /* memory fallback */ }
    window.fbq('track', 'Lead', { form_type: event.form_type, ...(event.custom_data || {}) }, { eventID: event.event_id });
};
export const trackVehicleView = (vehicle) => {
    if (!ready()) return;
    const key = `${location.pathname}:${vehicle.id}`;
    if (vehicleKey === key) return;
    vehicleKey = key;
    const data = { content_ids: [String(vehicle.stock_number || vehicle.id)], content_name: vehicle.name, content_type: 'product', currency: 'USD' };
    if (vehicle.raw_price != null && vehicle.raw_price !== '' && Number.isFinite(Number(vehicle.raw_price)) && Number(vehicle.raw_price) >= 0) data.value = Number(vehicle.raw_price);
    window.fbq('track', 'ViewContent', data, { eventID: uuid() });
};
// Local extension to the documented contract; emitted only after applied inventory filters.
export const trackSearch = (filters) => {
    if (!ready()) return;
    const query = Object.fromEntries(Object.entries(filters).filter(([key, value]) => key !== 'sort' && value !== '' && value !== null));
    const key = JSON.stringify(query);
    if (!Object.keys(query).length || key === searchKey || Date.now() - searchTime < 1000) return;
    searchKey = key; searchTime = Date.now();
    window.fbq('track', 'Search', { content_category: 'inventory', search_string: Object.entries(query).map(([k, v]) => `${k}:${v}`).join(' ').slice(0, 500) }, { eventID: uuid() });
};
