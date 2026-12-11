---
name: redis-queues-and-cache
description: Redis safety for Laravel queues and cache - eviction policy, instance isolation, job reliability, cache invalidation and stampede protection.
---

# Redis Queues And Cache

## When to use this skill

Use when a change touches `config/queue.php`, `config/cache.php`, `config/database.php` (redis), `.env*`/compose Redis settings, a `Job`/listener/schedule, `Cache::*`, or bulk Eloquent writes that cached data depends on.

## Applicability formula

- **When to apply:** any job, queue/cache config, Redis infra, cache key, or mass update/delete of cached models.
- **Must:** keep queue data on an instance that never evicts; make jobs idempotent; invalidate every cache key whose source rows change.
- **Must not:** share one Redis instance (or `maxmemory-policy`) between queues and evictable cache; rely on model events after a mass query write.
- **Done when:** eviction policy, timeouts and invalidation are explicit and verified with the commands below.
- **If conflict:** data durability of queues wins over cache hit rate; project infra decisions win for hosting details.

## Rules

- **Eviction is per instance.** `maxmemory` and `maxmemory-policy` belong to the server, not to a DB number. `REDIS_DB=0` / `REDIS_CACHE_DB=1` only separate keyspaces, they do NOT isolate memory pressure.
- `allkeys-lru` evicts ANY key, including TTL-less lists like `queues:default`, `queues:default:reserved`/`:delayed`: jobs vanish silently, no exception. `volatile-lru` evicts only keys with TTL (queues survive) but writes fail with OOM once non-TTL data fills memory. `noeviction` fails loudly.
- Queue instance: `maxmemory-policy noeviction`, persistence on (`appendonly yes`), memory alert at 70%. Cache instance: `allkeys-lru` (or `allkeys-lfu`), persistence off. Wire via separate `REDIS_HOST`/`REDIS_CACHE_HOST` and `redis.cache` connection.
- `retry_after` MUST be greater than the worker `--timeout` and the job `$timeout` (e.g. 3900 vs 3600); otherwise a still-running job is handed to a second worker.
- Jobs: set `$tries`, `backoff()`, `$timeout`, `failed()`; dispatch with `->afterCommit()`; assume at-least-once delivery, so use upsert/unique keys or a done-marker. Use `ShouldBeUnique` + `uniqueFor`, or `WithoutOverlapping`, for dedupe; the lock lives in the cache store, so it must not sit on an evicting instance. Schedule `queue:prune-failed`.
- Every `Cache::remember` has an explicit TTL and a namespaced key (`catalog:v1:product:{id}`); never `rememberForever` for data that changes.
- `Builder::update()/delete()/upsert()/insert()` skip model events and observers. Pair each with explicit `Cache::forget`/key-version bump for all affected keys, in the same transaction scope (`DB::afterCommit`).
- Hot expensive keys: use `Cache::flexible($key, [fresh, stale], fn)` or `Cache::lock($key, 10)->block(5, fn)` to avoid stampede.

## Acceptable / Unacceptable

- **Eviction**
  - Acceptable: queue Redis `maxmemory-policy noeviction`; separate cache Redis with `allkeys-lru`.
  - Unacceptable: one Redis, `allkeys-lru`, `REDIS_CACHE_DB=1` "for isolation".
- **Timeouts**
  - Acceptable: `'retry_after' => 3900` with `queue:work --timeout=3600`.
  - Unacceptable: `retry_after` 90 with a 10-minute CSV import job (duplicate runs).
- **Idempotency**
  - Acceptable: `Order::updateOrCreate(['external_id' => $id], $data)`; `implements ShouldBeUnique`.
  - Unacceptable: `Payment::create(...)` in a job that has `$tries = 5`.
- **Invalidation**
  - Acceptable: `Product::whereIn('id', $ids)->update($d); foreach ($ids as $id) Cache::forget("catalog:v1:product:$id");`
  - Unacceptable: same `update()` with no invalidation, relying on an observer that never fires.
- **TTL**
  - Acceptable: `Cache::remember($k, now()->addMinutes(10), $fn)`.
  - Unacceptable: `Cache::rememberForever($k, fn () => Product::all())`.

## Verification

- `redis-cli CONFIG GET maxmemory-policy` on the queue host returns `noeviction`.
- `redis-cli INFO stats | grep evicted_keys` is `0` on the queue instance; `redis-cli TTL queues:default` is `-1` (no TTL, so only noeviction protects it).
- `php artisan config:show queue.connections.redis` shows `retry_after` > worker timeout.
- `php artisan queue:failed` is empty or triaged; `rg -n "->(update|delete)\(" app` hits are each paired with invalidation.
