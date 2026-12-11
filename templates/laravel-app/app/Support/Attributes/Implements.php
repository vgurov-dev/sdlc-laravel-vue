<?php

declare(strict_types=1);

namespace App\Support\Attributes;

use Attribute;

/**
 * Связывает класс/метод реализации с ID требований из docs/modules/<module>/spec.yaml.
 *
 * Матрица трассируемости строится статически: python3 scripts/ci/generate-module-docs.py
 * (README модуля, --check в CI). Runtime-эффекта нет.
 *
 * Пример (атрибут): Implements('ORD-REQ-001', 'ORD-AC-002')
 */
#[Attribute(Attribute::TARGET_CLASS | Attribute::TARGET_METHOD | Attribute::TARGET_FUNCTION | Attribute::IS_REPEATABLE)]
final readonly class Implements
{
    /** @var list<string> */
    public array $ids;

    public function __construct(string ...$ids)
    {
        $this->ids = array_values($ids);
    }
}
