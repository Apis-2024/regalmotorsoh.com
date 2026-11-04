import test from 'node:test';
import assert from 'node:assert/strict';
import { initializeMetaPixel, configureMetaPixel } from '../../resources/js/Services/metaPixel.js';
import { setMarketingConsent } from '../../resources/js/Services/privacyConsent.js';
import { trackPageView, trackVehicleView, trackSearch, trackLead, trackPhoneLead, trackContactFormOpen } from '../../resources/js/Services/metaTracking.js';

test('consent, deduplication, payload and conversion triggers', () => {
    const calls = [];
    globalThis.CustomEvent = class { constructor(type) { this.type = type; } };
    globalThis.window = { fbq: (...args) => calls.push(args), dispatchEvent: () => {} };
    globalThis.location = { pathname: '/inventory/test', search: '' };
    const stored = new Map();
    globalThis.sessionStorage = { getItem: k => stored.get(k), setItem: (k,v) => stored.set(k,v) };
    const vehicle = { id: 1, stock_number: 'SW001', raw_price: 15000 };
    const event = { event_id: 'accepted-lead', marketing_consent_at_event: true, form_type: 'vehicle_inquiry', custom_data: { content_ids: ['SW001'], content_type: 'product', value: 15000, currency: 'USD' } };
    setMarketingConsent(false);
    trackPageView(); trackVehicleView(vehicle); trackLead(event); trackSearch({make:'ford'});
    assert.equal(calls.length, 0);
    setMarketingConsent(true);
    initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' });
    calls.length = 0;
    trackPageView(); trackPageView(); trackVehicleView(vehicle); trackVehicleView(vehicle);
    trackLead({...event,marketing_consent_at_event:false}); trackLead(event); trackLead(event);
    trackSearch({make:'ford'}); trackSearch({make:'ford'});
    trackPhoneLead('header'); trackContactFormOpen();
    assert.deepEqual(calls.map(c=>c[1]), ['PageView','ViewContent','Lead','Search']);
    assert.deepEqual(calls[1][2].content_ids, ['SW001']);
    assert.equal(calls[1][2].content_type, 'product');
    assert.equal(calls[2][3].eventID, 'accepted-lead');
    assert.equal(calls[2][2].value, 15000);
    assert.notEqual(calls[0][3].eventID,calls[1][3].eventID);
    location.pathname='/contact'; trackPageView(); location.pathname='/inventory/test'; trackPageView(); trackVehicleView(vehicle);
    assert.equal(calls.filter(c=>c[1]==='ViewContent').length, 2);
    setMarketingConsent(false); trackLead({...event,event_id:'new'}); trackVehicleView({id:2});
    assert.equal(calls.length,7);
});


test('price on request and missing prices never become zero-value vehicle events', () => {
    const calls = [];
    globalThis.CustomEvent = class { constructor(type) { this.type = type; } };
    globalThis.window = { fbq: (...args) => calls.push(args), dispatchEvent: () => {} };
    globalThis.location = { pathname: '/inventory/price-on-request', search: '' };
    setMarketingConsent(true);
    initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' });
    calls.length = 0;
    trackPageView();
    trackVehicleView({ id: 9, stock_number: 'POR-9', name: 'Vehicle on request', raw_price: null });
    trackVehicleView({ id: 9, stock_number: 'POR-9', name: 'Vehicle on request', raw_price: null });
    assert.deepEqual(calls.map(call => call[1]), ['PageView', 'ViewContent']);
    assert.equal('value' in calls[1][2], false);
    assert.deepEqual(calls[1][2].content_ids, ['POR-9']);
    assert.equal(calls[1][2].currency, 'USD');
    assert.equal(calls[1][2].content_name, 'Vehicle on request');
    location.pathname = '/inventory/missing-price';
    trackPageView();
    trackVehicleView({ id: 10 });
    assert.equal('value' in calls.at(-1)[2], false);
});


test('Pixel init is once per document; disabled, invalid and missing config block all browser events', () => {
    const calls = [];
    const events = [];
    const scripts = [];
    globalThis.CustomEvent = class { constructor(type) { this.type = type; } };
    globalThis.window = { fbq: (...args) => calls.push(args), dispatchEvent: event => events.push(event.type) };
    globalThis.document = { createElement: () => ({}), head: { appendChild: script => scripts.push(script) } };
    globalThis.location = { pathname: '/pixel-check', search: '' };
    setMarketingConsent(false);
    assert.equal(initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' }), false);
    setMarketingConsent(true);
    for (const tracking of [ {}, { meta_pixel_enabled: false, meta_pixel_id: '123456789' }, { meta_pixel_enabled: true, meta_pixel_id: '' }, { meta_pixel_enabled: true, meta_pixel_id: 'invalid' } ]) {
        assert.equal(initializeMetaPixel(tracking), false);
        trackPageView(); trackVehicleView({ id: 71 }); trackSearch({ make: 'Ford' });
        trackLead({ event_id: 'config-test', marketing_consent_at_event: true });
    }
    assert.deepEqual(calls, []);
    assert.deepEqual(scripts, []);
    assert.equal(initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' }), true);
    assert.equal(initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' }), true);
    trackPageView(); trackPageView();
    assert.equal(calls.filter(call => call[0] === 'init').length, 1);
    assert.equal(calls.filter(call => call[1] === 'PageView').length, 1);
    assert.deepEqual(events, ['meta-pixel-ready', 'meta-pixel-ready']);
    configureMetaPixel({ meta_pixel_enabled: false, meta_pixel_id: '123456789' });
    trackLead({ event_id: 'disabled-later', marketing_consent_at_event: true });
    assert.equal(calls.filter(call => call[1] === 'Lead').length, 0);
});

test('Pixel loader queues calls without credentials in the script URL', () => {
    const scripts = [];
    globalThis.window = { dispatchEvent: () => {} };
    globalThis.document = { createElement: () => ({}), head: { appendChild: script => scripts.push(script) } };
    globalThis.location = { pathname: '/queued', search: '' };
    setMarketingConsent(true);
    assert.equal(initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' }), true);
    trackPageView(); trackPageView();
    initializeMetaPixel({ meta_pixel_enabled: true, meta_pixel_id: '123456789' });
    assert.equal(scripts.length, 1);
    assert.equal(scripts[0].src, 'https://connect.facebook.net/en_US/fbevents.js');
    assert.equal(window.fbq.queue.filter(call => call[0] === 'init').length, 1);
    assert.equal(window.fbq.queue.filter(call => call[1] === 'PageView').length, 1);
});
