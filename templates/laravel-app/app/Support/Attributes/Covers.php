<?php

declare(strict_types=1);

namespace App\Support\Attributes;

use Attribute;

/**
 * Связывает тест-класс/метод с ID требований или AC из docs/modules/<module>/spec.yaml.
 *
 * Матрица трассируемости строится статически: python3 scripts/ci/generate-module-docs.py
 * (README модуля, --check в CI). Runtime-эффекта нет.
 *
 * Пример (атрибут): Covers('ORD-REQ-001', 'ORD-AC-002')
 */
#[Attribute(Attribute::TARGET_CLASS | Attribute::TARGET_METHOD | Attribute::IS_REPEATABLE)]
final readonly class Covers
{
    /** @var list<string> */
    public array $ids;

    public function __construct(string ...$ids)
    {
        $this->ids = array_values($ids);
    }
}
