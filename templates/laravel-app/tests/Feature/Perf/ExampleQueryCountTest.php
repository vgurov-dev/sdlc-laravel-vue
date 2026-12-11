<?php

declare(strict_types=1);

namespace Tests\Feature\Perf;

use Illuminate\Foundation\Testing\RefreshDatabase;
use Tests\Concerns\AssertsQueryCount;
use Tests\TestCase;

/**
 * TEMPLATE: query-count gate for a list endpoint. Replace the route / model with yours.
 * Traceability: mark with #[Covers('<PREFIX>-AC-NNN')] for the NFR acceptance criterion in spec.yaml.
 *
 * @group perf
 */
final class ExampleQueryCountTest extends TestCase
{
    use AssertsQueryCount;
    use RefreshDatabase;

    public function test_home_page_query_budget(): void
    {
        $this->assertMaxQueries(10, fn () => $this->get('/')->assertSuccessful());
    }

    public function test_list_has_no_n_plus_one(): void
    {
        if (! class_exists(\App\Models\Product::class) || ! method_exists(\App\Models\Product::class, 'factory')) {
            $this->markTestSkipped('Adapt to your list endpoint and model.');
        }

        $this->assertQueryCountDoesNotGrow(
            fn (int $n) => \App\Models\Product::factory()->count($n)->create(),
            fn () => $this->get('/products')->assertSuccessful(),
        );
    }
}
