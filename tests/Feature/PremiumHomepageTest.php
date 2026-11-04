<?php

declare(strict_types=1);

namespace Tests\Feature;

use App\Models\VehicleMake;
use App\Models\VehicleModel;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

final class PremiumHomepageTest extends TestCase
{
    use RefreshDatabase;

    public function test_home_search_options_expose_active_makes_and_correct_model_relationships(): void
    {
        $make = VehicleMake::query()->create(['name' => 'Toyota', 'slug' => 'toyota', 'is_active' => true]);
        VehicleMake::query()->create(['name' => 'Hidden', 'slug' => 'hidden', 'is_active' => false]);
        VehicleModel::query()->create(['name' => 'Camry', 'slug' => 'camry', 'vehicle_make_id' => $make->id, 'is_active' => true]);

        $this->get('/')->assertOk()->assertInertia(fn ($page) => $page
            ->has('searchOptions.makes', 1)
            ->where('searchOptions.makes.0.slug', 'toyota')
            ->where('searchOptions.models.0.make_slug', 'toyota')
            ->has('featuredVehicles', 0));
    }
}
