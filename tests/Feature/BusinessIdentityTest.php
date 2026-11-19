<?php
declare(strict_types=1);
namespace Tests\Feature;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;
final class BusinessIdentityTest extends TestCase {
 use RefreshDatabase;
 protected function setUp(): void { parent::setUp(); config(['site.name'=>"Regal Motors",'site.short_name'=>"Regal Motors",'site.domain'=>'regalmotorsoh.com','site.address'=>'4311 Market St, Youngstown, OH 44512','site.city'=>'Youngstown','site.state'=>'OH','site.zip'=>'44512','site.country'=>'US','site.phone'=>'+1 330-629-2290','site.phone_tel'=>'+13306292290','site.email'=>'sales@regalmotorsoh.com','site.maps_url'=>'https://maps.app.goo.gl/nvF3BGeifAcmS7Bn7','site.maps_embed_url'=>'https://www.google.com/maps?q=4311+Market+St,+Youngstown,+OH+44512&output=embed','site.tagline'=>'Your next drive starts in Youngstown.','app.url'=>'https://regalmotorsoh.com']); }
 public function test_public_pages_share_regal_motors_identity(): void { foreach (['/','/contact','/about','/inventory','/privacy-policy','/terms'] as $path) { $this->get($path)->assertOk()->assertInertia(fn ($page) => $page->where('site.name', "Regal Motors")->where('site.city', 'Youngstown')->where('site.state', 'OH')->where('site.phone_tel', '+13306292290')); } $this->get('/sitemap.xml')->assertOk()->assertSee('/contact'); }
 public function test_preflight_accepts_configured_regal_motors_integrations(): void { config(['services.usebasin.endpoint'=>'https://usebasin.com/f/0123456789','services.meta.pixel_enabled'=>false,'services.meta.capi_enabled'=>false,'app.url'=>'https://regalmotorsoh.com']); $this->artisan('app:integrations:check')->assertSuccessful(); }
}
