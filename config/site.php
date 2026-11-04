<?php

declare(strict_types=1);

return [
    'name' => env('SITE_NAME', "Dano's 209 Auto Sales"),
    'short_name' => env('SITE_SHORT_NAME', "Dano's 209 Auto Sales"),
    'legal_name' => env('SITE_LEGAL_NAME'),
    'tagline' => env('SITE_TAGLINE', 'Your next drive starts in Port Jervis.'),
    'domain' => env('SITE_DOMAIN', 'danos209autosales.com'),
    'phone' => env('SITE_PHONE', '+1 845-856-2117'),
    'phone_tel' => env('SITE_PHONE_TEL', '+18458562117'),
    'email' => env('SITE_EMAIL', 'sales@danos209autosales.com'),
    'address' => env('SITE_ADDRESS', '333 US-209, Port Jervis, NY 12771'),
    'maps_url' => env('SITE_MAPS_URL', 'https://maps.app.goo.gl/D6dJG84Qe6wyNhXb7'),
    'maps_embed_url' => env('SITE_MAPS_EMBED_URL', 'https://www.google.com/maps?q=333+US-209,+Port+Jervis,+NY+12771&output=embed'),
    'city' => env('SITE_CITY', 'Port Jervis'),
    'state' => env('SITE_STATE', 'NY'),
    'zip' => env('SITE_ZIP', '12771'),
    'country' => env('SITE_COUNTRY', 'US'),
    'business_hours' => env('SITE_BUSINESS_HOURS', 'Mon–Fri 10 AM–5 PM · Sat 10 AM–2 PM · Sun closed'),
    'logo' => env('SITE_LOGO', '/images/brand/danos-209-logo.svg'),
    'features' => ['financing' => filter_var(env('SITE_FINANCING_ENABLED', false), FILTER_VALIDATE_BOOL)],
    'team' => [
        ['name' => 'Daniel Harper', 'role' => 'General Manager', 'image' => '/images/team/daniel-brooks.webp', 'image_alt' => 'Daniel Harper, General Manager', 'biography' => 'Helps customers start with the vehicle details and next steps that matter.', 'is_active' => true, 'display_order' => 1],
        ['name' => 'Maya Collins', 'role' => 'Sales Specialist', 'image' => '/images/team/maya-collins.webp', 'image_alt' => 'Maya Collins, Sales Specialist', 'biography' => 'Guides shoppers through inventory questions, features, and visit planning.', 'is_active' => true, 'display_order' => 2],
        ['name' => 'Alex Bennett', 'role' => 'Inventory Specialist', 'image' => '/images/team/alex-bennett.webp', 'image_alt' => 'Alex Bennett, Inventory Specialist', 'biography' => 'Keeps listing information organized so each vehicle is easier to explore.', 'is_active' => true, 'display_order' => 3],
    ],
];
