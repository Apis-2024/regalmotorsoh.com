<?php

declare(strict_types=1);

namespace Tests\Feature;

use App\Models\Vehicle;
use App\Models\VehicleMake;
use App\Models\VehicleModel;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

final class WebsiteAuditTest extends TestCase
{
    use RefreshDatabase;

    public function test_policy_pages_and_sitemap_use_client_approved_periods_and_distinct_terms(): void
    {
        foreach (['/warranty' => '90-Day / 3,000-Mile Limited Warranty', '/guarantee' => '72-Hour / 250-Mile Money-Back Guarantee', '/nationwide-delivery' => 'Vehicle Delivery Information'] as $path => $title) {
            $this->get($path)->assertOk()->assertInertia(fn ($page) => $page->component('BuyerInformation')->where('information.title', $title));
            $this->get('/sitemap.xml')->assertOk()->assertSee(url($path));
        }
        $this->get('/money-back-guarantee')->assertRedirect('/guarantee')->assertStatus(301);
        $this->get('/return-policy')->assertRedirect('/guarantee')->assertStatus(301);
        $this->get('/sitemap.xml')->assertDontSee(url('/return-policy'))->assertDontSee(url('/money-back-guarantee'));
        $this->assertNotSame(config('buyer_information.warranty.sections'), config('buyer_information.guarantee.sections'));
        $this->assertCount(4, config('buyer_information.warranty.steps'));
        $this->assertCount(4, config('buyer_information.guarantee.steps'));
        $this->assertSame('Warranty question', config('buyer_information.warranty.subject'));
        $this->assertSame('Guarantee question', config('buyer_information.guarantee.subject'));
        $copy = json_encode(config('buyer_information'));
        foreach (['90-day', '3,000', '72-hour', '250-mile'] as $approved) {
            $this->assertStringContainsString($approved, $copy);
        }
        foreach (['has not been confirmed', 'No standard mileage allowance', 'No dealership-wide money-back guarantee', 'A standard return window is not advertised'] as $retired) {
            $this->assertStringNotContainsString($retired, $copy);
        }
    }

    public function test_inventory_filter_pagination_detail_and_visibility_with_database_data(): void
    {
        $make = VehicleMake::query()->create(['name' => 'Ford', 'slug' => 'ford', 'is_active' => true]);
        $model = VehicleModel::query()->create(['vehicle_make_id' => $make->id, 'name' => 'Focus', 'slug' => 'focus', 'is_active' => true]);
        for ($i = 1; $i <= 15; $i++) {
            $vehicle = Vehicle::query()->create(['vehicle_make_id' => $make->id, 'vehicle_model_id' => $model->id, 'name' => 'Ford Focus '.$i, 'slug' => 'ford-focus-'.$i, 'year' => 2020, 'price' => 10000 + $i * 100, 'is_active' => $i !== 15, 'status' => $i === 14 ? Vehicle::STATUS_SOLD : Vehicle::STATUS_AVAILABLE, 'published_at' => now()]);
        }
        $this->get('/inventory')->assertOk()->assertInertia(fn ($page) => $page->where('vehicles.total', 13)->has('vehicles.data', 12));
        $this->get('/inventory?page=2')->assertOk()->assertInertia(fn ($page) => $page->has('vehicles.data', 1));
        $this->get('/inventory?make=ford&price_max=10500&sort=price_asc')->assertOk()->assertInertia(fn ($page) => $page->where('vehicles.total', 5)->where('vehicles.data.0.slug', 'ford-focus-1'));
        $this->get('/inventory?make=missing')->assertOk()->assertInertia(fn ($page) => $page->where('vehicles.total', 0));
        $this->get('/inventory/ford-focus-1')->assertOk()->assertInertia(fn ($page) => $page->where('vehicle.raw_price', '10100.00')->has('vehicle.seo_title')->has('site.phone')->has('site.domain'));
        $this->get('/inventory/ford-focus-14')->assertNotFound();
        $this->get('/inventory/ford-focus-15')->assertNotFound();
        $this->get('/sitemap.xml')->assertDontSee('ford-focus-14')->assertDontSee('ford-focus-15');
    }

    public function test_no_provider_endpoint_or_server_credentials_are_shared_to_browser(): void
    {
        config(['services.usebasin.endpoint' => 'https://usebasin.com/f/private-test-endpoint', 'services.meta.capi_access_token' => 'server-only-token']);
        $response = $this->get('/contact')->assertOk();
        $response->assertDontSee('private-test-endpoint')->assertDontSee('server-only-token');
        $this->get('/admin')->assertRedirect();
        $this->get('/robots.txt')->assertOk()->assertSee('Disallow: /admin')->assertSee('Sitemap:');
    }

    public function test_integration_preflight_fails_closed_without_exposing_values(): void
    {
        config(['site.address' => '318 Spruce St, Windber, PA 15963, USA', 'site.city' => 'Windber', 'site.tagline' => 'Pre-owned vehicles in Windber, Pennsylvania', 'services.usebasin.endpoint' => 'https://usebasin.com/f/576863b9473a', 'services.meta.pixel_enabled' => false, 'services.meta.capi_enabled' => false, 'services.meta.capi_test_event_code' => null]);
        $this->artisan('app:integrations:check')->assertSuccessful();
        config(['services.usebasin.endpoint' => null]);
        $this->artisan('app:integrations:check')->expectsOutputToContain('USEBASIN_FORM_ENDPOINT')->assertFailed();
        config(['services.usebasin.endpoint' => 'https://usebasin.com/f/576863b9473a', 'services.meta.capi_enabled' => true, 'services.meta.pixel_id' => '123456789', 'services.meta.capi_access_token' => null]);
        $this->artisan('app:integrations:check')->expectsOutputToContain('META_CAPI_ACCESS_TOKEN')->assertFailed();
        config(['services.meta.capi_access_token' => 'fake-token', 'services.meta.graph_api_version' => 'invalid']);
        $this->artisan('app:integrations:check')->expectsOutputToContain('META_CAPI_API_VERSION')->assertFailed();
    }
}
