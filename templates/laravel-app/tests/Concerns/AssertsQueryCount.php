<?php

declare(strict_types=1);

namespace Tests\Concerns;

use Closure;
use Illuminate\Database\Events\QueryExecuted;
use Illuminate\Support\Facades\DB;

/**
 * Per-PR performance gate: catch N+1 by counting SQL queries per request / action.
 *
 * Usage in a Feature test:
 *   use AssertsQueryCount;
 *   $this->assertMaxQueries(6, fn () => $this->get('/orders')->assertOk());
 *   $this->assertQueryCountDoesNotGrow(fn (int $n) => Order::factory()->count($n)->create(),
 *       fn () => $this->get('/orders')->assertOk());
 *
 * Budgets come from the contract / data-spec (expected volumes) and NFR profile (docs/arch/nfr-profile.md).
 */
trait AssertsQueryCount
{
    /** @var list<string> */
    private array $recordedQueries = [];

    /**
     * @return list<string> SQL of every query executed inside $callback
     */
    protected function recordQueries(Closure $callback): array
    {
        $this->recordedQueries = [];
        DB::listen(function (QueryExecuted $query): void {
            $this->recordedQueries[] = $query->sql;
        });
        DB::flushQueryLog();
        DB::enableQueryLog();
        try {
            $callback();
        } finally {
            DB::disableQueryLog();
        }

        return $this->recordedQueries;
    }

    protected function assertMaxQueries(int $max, Closure $callback, string $message = ''): void
    {
        $queries = $this->recordQueries($callback);
        $this->assertLessThanOrEqual(
            $max,
            count($queries),
            ($message !== '' ? $message.PHP_EOL : '')
                .sprintf('Expected at most %d queries, got %d:%s%s', $max, count($queries), PHP_EOL, implode(PHP_EOL, $queries)),
        );
    }

    /**
     * N+1 detector: the query count must not depend on the number of rows.
     *
     * @param  Closure(int): mixed  $seed  creates N rows
     */
    protected function assertQueryCountDoesNotGrow(Closure $seed, Closure $action, int $small = 2, int $large = 20): void
    {
        $seed($small);
        $few = count($this->recordQueries($action));
        $seed($large - $small);
        $lots = count($this->recordQueries($action));

        $this->assertSame($few, $lots, sprintf('Query count grows with rows (%d rows: %d queries, %d rows: %d queries) — likely N+1; add eager loading.', $small, $few, $large, $lots));
    }
}
