<?php
declare(strict_types=1);
namespace Tests\Feature;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;
final class BusinessIdentityTest extends TestCase {
 use RefreshDatabase;
 protected function setUp(): void { parent::setUp(); config(['site.name'=>"Dano's 209 Auto Sales",'site.short_name'=>"Dano's 209 Auto Sales",'site.domain'=>'danos209autosales.com','site.address'=>'333 US-209, Port Jervis, NY 12771','site.city'=>'Port Jervis','site.state'=>'NY','site.zip'=>'12771','site.country'=>'US','site.phone'=>'+1 845-856-2117','site.phone_tel'=>'+18458562117','site.email'=>'sales@danos209autosales.com','site.maps_url'=>'https://maps.app.goo.gl/D6dJG84Qe6wyNhXb7','site.maps_embed_url'=>'https://www.google.com/maps?q=333+US-209,+Port+Jervis,+NY+12771&output=embed','site.tagline'=>'Your next drive starts in Port Jervis.','app.url'=>'https://danos209autosales.com']); }
 public function test_public_pages_share_danos_identity(): void { foreach (['/','/contact','/about','/inventory','/privacy-policy','/terms'] as $path) { $this->get($path)->assertOk()->assertInertia(fn ($page) => $page->where('site.name', "Dano's 209 Auto Sales")->where('site.city', 'Port Jervis')->where('site.state', 'NY')->where('site.phone_tel', '+18458562117')); } $this->get('/sitemap.xml')->assertOk()->assertSee('/contact'); }
 public function test_preflight_accepts_configured_danos_integrations(): void { config(['services.usebasin.endpoint'=>'https://usebasin.com/f/0123456789','services.meta.pixel_enabled'=>false,'services.meta.capi_enabled'=>false,'app.url'=>'https://danos209autosales.com']); $this->artisan('app:integrations:check')->assertSuccessful(); }
}
