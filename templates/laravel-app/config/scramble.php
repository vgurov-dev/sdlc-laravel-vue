<?php

// Scramble 0.13.x (dedoc/scramble) — OpenAPI from Laravel routes, FormRequests and API Resources.
// Copy into <app_dir>/config/scramble.php (or publish: php artisan vendor:publish --tag=scramble-config
// and keep these keys). Export: `composer api:export` → api/openapi.json (committed).
// CI: php-quality checks drift (export == committed file); job `api-contracts` runs oasdiff breaking
// against the PR base. Docs: docs/kit/api-contracts.md.

return [
    // Only routes under this prefix are documented (default Laravel API prefix).
    'api_path' => 'api',

    'api_domain' => null,

    'export_path' => 'api.json',

    'info' => [
        // Bump on intentional breaking changes; oasdiff ERR fails the PR otherwise.
        'version' => env('API_VERSION', '1.0.0'),
        'description' => '',
    ],

    'ui' => [
        'title' => null,
        'theme' => 'light',
        'hide_try_it' => false,
        'hide_schemas' => false,
        'logo' => '',
        'try_it_credentials_policy' => 'include',
        'layout' => 'responsive',
    ],

    'servers' => null,

    'enum_cases_description_strategy' => 'description',

    // Docs UI (/docs/api) only outside production: agents and CI touch dev/stands only.
    'middleware' => [
        'web',
        \Dedoc\Scramble\Http\Middleware\RestrictedDocsAccess::class,
    ],

    'extensions' => [],
];
