<?php

declare(strict_types=1);

namespace Database\Seeders;

use App\Models\Vehicle;
use App\Models\VehicleImage;
use App\Models\VehicleMake;
use App\Models\VehicleModel;
use Illuminate\Database\Seeder;
use Illuminate\Support\Str;
use RuntimeException;

final class RegalLocalPreviewSeeder extends Seeder
{
    public function run(): void
    {
        if (! app()->environment('local')) {
            throw new RuntimeException('Regal preview vehicles may only be seeded locally.');
        }

        $vehicles = [
            ['Ford', 'F-150', 'truck', 'RG-DEMO-001', 'images/regal/vehicles/ford-f150.webp'],
            ['Subaru', 'Outback', 'wagon', 'RG-DEMO-002', 'images/regal/vehicles/subaru-outback.jpg'],
            ['Volvo', 'XC90', 'suv', 'RG-DEMO-003', 'images/regal/hero-volvo.jpg'],
        ];

        foreach ($vehicles as [$makeName, $modelName, $bodyType, $stockNumber, $imagePath]) {
            if (! is_file(public_path($imagePath))) {
                throw new RuntimeException("Preview image is missing: {$imagePath}");
            }

            $make = VehicleMake::query()->updateOrCreate(
                ['slug' => Str::slug($makeName)],
                ['name' => $makeName, 'description' => null, 'logo' => null, 'is_active' => true],
            );
            $model = VehicleModel::query()->updateOrCreate(
                ['vehicle_make_id' => $make->id, 'slug' => Str::slug($modelName)],
                ['name' => $modelName, 'description' => null, 'is_active' => true, 'sort_order' => 1],
            );

            $name = "{$makeName} {$modelName} (Demo)";
            $vehicle = Vehicle::query()->updateOrCreate(
                ['stock_number' => $stockNumber],
                [
                    'vehicle_make_id' => $make->id,
                    'vehicle_model_id' => $model->id,
                    'name' => $name,
                    'slug' => Str::slug("{$makeName}-{$modelName}-{$stockNumber}"),
                    'vin' => null,
                    'year' => null,
                    'price' => null,
                    'price_on_request' => true,
                    'mileage' => null,
                    'condition' => Vehicle::CONDITION_USED,
                    'body_type' => $bodyType,
                    'transmission' => null,
                    'drivetrain' => null,
                    'engine' => null,
                    'fuel_type' => null,
                    'exterior_color' => null,
                    'interior_color' => null,
                    'short_description' => 'Illustrative local preview vehicle. This is not an actual Regal Motors listing or offer for sale.',
                    'description' => 'This vehicle is sample data for checking the local catalog layout and inquiry interface. Its photo is illustrative. Contact Regal Motors for actual inventory and verified vehicle details.',
                    'features' => [],
                    'main_image' => $imagePath,
                    'status' => Vehicle::STATUS_AVAILABLE,
                    'is_featured' => true,
                    'is_active' => true,
                    'published_at' => now(),
                    'seo_title' => "{$name} | Local Catalog Preview",
                    'seo_description' => 'Illustrative local catalog preview vehicle. Not an actual offer for sale.',
                ],
            );

            $vehicle->images()->delete();
            VehicleImage::query()->create([
                'vehicle_id' => $vehicle->id,
                'path' => $imagePath,
                'alt' => "{$makeName} {$modelName} outdoors with its license plate obscured",
                'sort_order' => 0,
                'is_main' => true,
            ]);
        }
    }
}
