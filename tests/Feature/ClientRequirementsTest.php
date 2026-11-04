<?php
declare(strict_types=1);
namespace Tests\Feature;
use App\Models\Vehicle;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;
final class ClientRequirementsTest extends TestCase {
 use RefreshDatabase;
 public function test_financing_route_is_hidden_and_not_in_sitemap(): void { $this->get('/finance')->assertNotFound(); $this->post('/finance')->assertNotFound(); $this->get('/sitemap.xml')->assertDontSee('/finance'); }
 public function test_team_shared_props_only_include_active_members_in_order(): void { config(['site.team'=>[['name'=>'Second','display_order'=>2,'is_active'=>true],['name'=>'Hidden','display_order'=>0,'is_active'=>false],['name'=>'First','display_order'=>1,'is_active'=>true]]]); $this->get('/our-team')->assertOk()->assertInertia(fn($page)=>$page->has('site.team',2)->where('site.team.0.name','First')->where('site.team.1.name','Second')); }
 public function test_preview_seed_remains_non_production_only(): void { $this->artisan('inventory:seed-client-preview')->assertSuccessful(); $this->assertDatabaseCount('vehicles',1); config(['app.env'=>'production']); $this->app->detectEnvironment(fn()=>'production'); $this->artisan('inventory:seed-client-preview')->assertFailed(); }
}
