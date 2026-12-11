<?php

declare(strict_types=1);

namespace Tests\Benchmark;

use PhpBench\Attributes as Bench;

/**
 * TEMPLATE: PHPBench micro-benchmark for hot code (price calculation, search query building, serialization).
 * CI (reusable-phpbench.yml) runs the same suite on the base branch and on the PR in one job and fails when
 * the PR is slower than the tolerance (relative comparison — GitHub-hosted runners are noisy).
 */
#[Bench\Revs(1000)]
#[Bench\Iterations(5)]
#[Bench\Warmup(1)]
#[Bench\RetryThreshold(5.0)]
final class ExampleBench
{
    /** @var list<array{price: int, qty: int}> */
    private array $lines = [];

    public function setUp(): void
    {
        for ($i = 0; $i < 200; $i++) {
            $this->lines[] = ['price' => 1000 + $i, 'qty' => 1 + ($i % 5)];
        }
    }

    #[Bench\BeforeMethods('setUp')]
    #[Bench\Subject]
    public function benchCartTotal(): int
    {
        $total = 0;
        foreach ($this->lines as $line) {
            $total += $line['price'] * $line['qty'];
        }

        return $total;
    }
}
