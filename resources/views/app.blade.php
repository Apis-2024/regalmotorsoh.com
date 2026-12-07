<!DOCTYPE html>
<html lang="{{ str_replace('_', '-', app()->getLocale()) }}">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="csrf-token" content="{{ csrf_token() }}">
    @php
        // Use the controller's filtered props, including dealer/vehicle disclosure filtering.
        $publicVehicle = $page['props']['vehicle'] ?? null;
        $vehicleTitle = is_array($publicVehicle) ? ($publicVehicle['seo_title'] ?? $publicVehicle['name']) : null;
        $canonical = 'https://'.config('site.domain').request()->getPathInfo();
    @endphp
    <title data-inertia="">{{ $vehicleTitle ? $vehicleTitle.' | '.config('site.name') : config('site.name') }}</title>
    @if ($publicVehicle)
        <meta data-inertia="description" name="description" content="{{ $publicVehicle['seo_description'] }}">
        <link data-inertia="canonical" rel="canonical" href="{{ $canonical }}">
        <meta data-inertia="og:title" property="og:title" content="{{ $vehicleTitle }} | {{ config('site.name') }}">
        <meta data-inertia="og:description" property="og:description" content="{{ $publicVehicle['seo_description'] }}">
        <meta data-inertia="og:type" property="og:type" content="product">
        <meta data-inertia="og:url" property="og:url" content="{{ $canonical }}">
        <meta data-inertia="og:site_name" property="og:site_name" content="{{ config('site.name') }}">
        <meta data-inertia="og:image" property="og:image" content="{{ $publicVehicle['main_image'] }}">
        <meta data-inertia="twitter:card" name="twitter:card" content="summary_large_image">
        <meta data-inertia="twitter:title" name="twitter:title" content="{{ $vehicleTitle }} | {{ config('site.name') }}">
        <meta data-inertia="twitter:description" name="twitter:description" content="{{ $publicVehicle['seo_description'] }}">
        <meta data-inertia="twitter:image" name="twitter:image" content="{{ $publicVehicle['main_image'] }}">
    @endif
    <meta name="theme-color" content="#132933">
    <link rel="preload" href="{{ Vite::asset('public/fonts/regal/dm-sans-latin.woff2') }}" as="font" type="font/woff2" crossorigin>
    @if (request()->routeIs('our-team') && config('site.team.0.image'))
        <link rel="preload" as="image" href="{{ config('site.team.0.image') }}" fetchpriority="high">
    @endif
    <link rel="icon" type="image/svg+xml" href="/favicon-regal.svg">
    <link rel="manifest" href="/site.webmanifest?v=1">

    @vite(['resources/css/app.css', 'resources/css/regal.css', 'resources/js/app.js'])
    @inertiaHead
</head>
<body class="antialiased">
@inertia
</body>
</html>
