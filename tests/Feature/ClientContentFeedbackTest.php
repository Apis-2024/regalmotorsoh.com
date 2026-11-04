<?php

declare(strict_types=1);

namespace Tests\Feature;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\TestCase;

final class ClientContentFeedbackTest extends TestCase
{
    use RefreshDatabase;

    public function test_unverified_employees_are_not_published(): void
    {
        $this->assertSame([], config('site.team'));
        $this->get('/about')->assertOk()->assertInertia(fn ($page) => $page->has('site.team', 0));
        for ($i = 1; $i <= 8; $i++) {
            $this->assertFileExists(public_path('images/premium/people-'.$i.'.webp'));
        }
    }

    public function test_finance_is_not_publicly_available(): void
    {
        $this->get('/finance')->assertNotFound();
        $this->post('/finance')->assertNotFound();
        $this->get('/sitemap.xml')->assertDontSee('/finance');
    }
}
