<?php

declare(strict_types=1);

$address = env('SITE_ADDRESS', '4311 Market St, Youngstown, OH 44512, USA');
$mapsUrl = env('SITE_MAPS_URL') ?: 'https://www.google.com/maps/search/?api=1&query='.rawurlencode($address);

return [
    'name' => env('SITE_PUBLIC_NAME', 'Regal Motors'),
    'short_name' => env('SITE_SHORT_NAME', 'Regal Motors'),
    'tagline' => env('SITE_TAGLINE') ?: 'Used vehicles in Youngstown, Ohio.',
    'domain' => env('SITE_DOMAIN', 'regalmotorsoh.com'),
    'phone' => env('SITE_PHONE', '(330) 629-2290'),
    'phone_tel' => env('SITE_PHONE_TEL', '+13306292290'),
    'email' => env('SITE_EMAIL') ?: 'sales@regalmotorsoh.com',
    'address' => $address,
    'google_place_id' => env('GOOGLE_PLACES_PLACE_ID', env('GOOGLE_PLACE_ID')) ?: null,
    'maps_url' => $mapsUrl,
    'maps_directions_url' => env('SITE_MAPS_DIRECTIONS_URL') ?: 'https://www.google.com/maps/dir/?api=1&destination='.rawurlencode($address),
    'maps_embed_url' => env('SITE_MAPS_EMBED_URL') ?: 'https://www.google.com/maps?output=embed&q='.rawurlencode($address),
    'city' => env('SITE_CITY', 'Youngstown'),
    'state' => env('SITE_STATE', 'OH'),
    'state_name' => env('SITE_STATE_NAME', 'Ohio'),
    'zip' => env('SITE_ZIP', '44512'),
    'country' => env('SITE_COUNTRY', 'USA'),
    'business_hours' => env('SITE_BUSINESS_HOURS') ?: null,
    'opening_hours' => [],
    'logo' => env('SITE_LOGO') ?: '/images/brand/regal-motors-logo.svg',
    'legal_updated' => 'December 5, 2026',
    'team_demo' => true,
    'team' => [
        ['name' => 'Marcus Bennett', 'role' => 'General Manager', 'image' => '/images/regal/team/marcus-bennett.webp', 'bio' => 'Marcus keeps conversations clear from the first question through the paperwork. He makes time for the details that help shoppers decide with confidence.'],
        ['name' => 'Olivia Carter', 'role' => 'Sales Manager', 'image' => '/images/regal/team/olivia-carter.webp', 'bio' => 'Olivia helps visitors compare options at their own pace, with straightforward answers about features, availability, and next steps.'],
        ['name' => 'Daniel Brooks', 'role' => 'Vehicle Specialist', 'image' => '/images/regal/team/daniel-brooks.webp', 'bio' => 'Daniel enjoys helping drivers narrow down the right fit for everyday life, whether that means a truck, sedan, or family SUV.'],
        ['name' => 'Sophia Ramirez', 'role' => 'Customer Experience Lead', 'image' => '/images/regal/team/sophia-ramirez.webp', 'bio' => 'Sophia makes sure inquiries reach the right person and helps visitors know what to expect before they arrive.'],
        ['name' => 'James Walker', 'role' => 'Inventory Manager', 'image' => '/images/regal/team/james-walker.webp', 'bio' => 'James keeps vehicle information organized and helps the team follow up on equipment, condition, and availability.'],
        ['name' => 'Maya Thompson', 'role' => 'Vehicle Specialist', 'image' => '/images/regal/team/maya-thompson.webp', 'bio' => 'Maya listens first, then walks shoppers through the details that matter to them, from cabin space to everyday usability.'],
        ['name' => 'Ethan Parker', 'role' => 'Sales Associate', 'image' => '/images/regal/team/ethan-parker.webp', 'bio' => 'Ethan helps visitors explore the current lineup and prepares clear answers for a productive dealership visit.'],
        ['name' => 'Isabella Reed', 'role' => 'Office Coordinator', 'image' => '/images/regal/team/isabella-reed.webp', 'bio' => 'Isabella helps keep visits and paperwork moving smoothly, so customers can stay focused on their questions.'],
    ],
];
