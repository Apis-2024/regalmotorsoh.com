import '../css/app.css';

import {createInertiaApp} from '@inertiajs/vue3';
import {createApp, h} from 'vue';
import SiteLayout from './Layouts/SiteLayout.vue';

const appName = "Dano's 209 Auto Sales";

createInertiaApp({
    title: (title) => title || appName,
    resolve: (name) => {
        const pages = import.meta.glob('./Pages/**/*.vue', {eager: true});

        const page = pages[`./Pages/${name}.vue`];
        page.default.layout ??= SiteLayout;
        return page;
    },
    setup({el, App, props, plugin}) {
        createApp({render: () => h(App, props)})
            .use(plugin)
            .mount(el);
    },
});
