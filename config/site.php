<?php

declare(strict_types=1);

return [
    'name' => env('SITE_NAME', "Regal Motors"),
    'short_name' => env('SITE_SHORT_NAME', "Regal Motors"),
    'legal_name' => env('SITE_LEGAL_NAME'),
    'tagline' => env('SITE_TAGLINE', 'Your next drive starts in Youngstown.'),
    'domain' => env('SITE_DOMAIN', 'regalmotorsoh.com'),
    'phone' => env('SITE_PHONE', '+1 330-629-2290'),
    'phone_tel' => env('SITE_PHONE_TEL', '+13306292290'),
    'email' => env('SITE_EMAIL', 'sales@regalmotorsoh.com'),
    'address' => env('SITE_ADDRESS', '4311 Market St, Youngstown, OH 44512'),
    'maps_url' => env('SITE_MAPS_URL', 'https://maps.app.goo.gl/nvF3BGeifAcmS7Bn7'),
    'maps_embed_url' => env('SITE_MAPS_EMBED_URL', 'https://www.google.com/maps?q=4311+Market+St,+Youngstown,+OH+44512&output=embed'),
    'city' => env('SITE_CITY', 'Youngstown'),
    'state' => env('SITE_STATE', 'OH'),
    'zip' => env('SITE_ZIP', '44512'),
    'country' => env('SITE_COUNTRY', 'US'),
    'business_hours' => env('SITE_BUSINESS_HOURS', 'Mon–Fri 11 AM–4:30 PM · Sat 11 AM–3 PM · Sun Closed'),
    'logo' => env('SITE_LOGO', '/images/brand/regal-motors-logo.svg'),
    'features' => ['financing' => filter_var(env('SITE_FINANCING_ENABLED', false), FILTER_VALIDATE_BOOL)],
    'team' => [],
];
