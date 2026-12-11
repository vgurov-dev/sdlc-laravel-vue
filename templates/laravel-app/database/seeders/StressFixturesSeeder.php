<?php

declare(strict_types=1);

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\App;
use Illuminate\Support\Str;
use RuntimeException;

/**
 * Stress fixtures for UI probes (templates/laravel-app/tests/ui-probes) and stand checks.
 *
 * States per screen (frontend-plan § UX states, skill `ui-states`):
 *   empty      — nothing to show (tables truncated by the seeder caller / fresh DB)
 *   one        — a single record
 *   many       — STRESS_MANY rows (default 250) to exercise pagination / long lists
 *   long-text  — max-length strings, no spaces, mixed scripts, to catch overflow and clipping
 *
 * Usage (dev / stand only — never production):
 *   php artisan db:seed --class=StressFixturesSeeder
 *   STRESS_STATE=long-text php artisan db:seed --class=StressFixturesSeeder
 *
 * TEMPLATE: replace the `seedCatalog()` body with your own factories. Keep the four states.
 */
final class StressFixturesSeeder extends Seeder
{
    public const LONG_WORD = 'Сверхдлинноеназваниебезпробеловдляпроверкипереносаиобрезкитекста_VeryLongUnbrokenWordForOverflowChecks_0123456789';

    public function run(): void
    {
        if (App::environment('production')) {
            throw new RuntimeException('StressFixturesSeeder must never run in production.');
        }

        $state = (string) env('STRESS_STATE', 'all');
        $many = (int) env('STRESS_MANY', 250);

        match ($state) {
            'empty' => null,
            'one' => $this->seedCatalog(1, false),
            'many' => $this->seedCatalog($many, false),
            'long-text' => $this->seedCatalog(5, true),
            default => $this->seedAll($many),
        };
    }

    private function seedAll(int $many): void
    {
        $this->seedCatalog($many, false);
        $this->seedCatalog(5, true);
    }

    /**
     * Example body. Replace `\App\Models\Product` with your model and factory.
     */
    private function seedCatalog(int $count, bool $longText): void
    {
        if (! class_exists(\App\Models\Product::class)) {
            $this->command?->warn('StressFixturesSeeder: App\\Models\\Product not found — adapt seedCatalog() to your models.');

            return;
        }

        \App\Models\Product::factory()
            ->count($count)
            ->state(fn (): array => $longText ? [
                'name' => Str::limit(self::LONG_WORD.' '.Str::repeat('очень длинный текст ', 20), 255, ''),
                'description' => Str::repeat(self::LONG_WORD.' ', 40),
            ] : [])
            ->create();
    }
}
