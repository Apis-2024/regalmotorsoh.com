<?php
declare(strict_types=1);
namespace Tests\Feature;
use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;
final class ClientContentFeedbackTest extends TestCase {
 use RefreshDatabase;
 public function test_team_profiles_are_configured_and_public(): void { $members=config('site.team'); $this->assertCount(3,$members); foreach($members as $member){$this->assertNotEmpty($member['name']);$this->assertNotEmpty($member['role']);$this->assertNotEmpty($member['biography']);$this->assertFileExists(public_path(ltrim($member['image'],'/')));} $this->get('/our-team')->assertOk()->assertInertia(fn($page)=>$page->has('site.team',3)); }
 public function test_finance_is_not_publicly_available(): void { $this->get('/finance')->assertNotFound(); $this->post('/finance')->assertNotFound(); $this->get('/sitemap.xml')->assertDontSee('/finance'); }
}
