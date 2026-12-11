---
name: filament-livewire-patterns
description: Filament 5 / Livewire 3+ safety patterns - hydration, N+1, server-side authorization, file uploads and queued heavy work.
---

# Filament / Livewire Patterns

## When to use this skill

Use when creating or changing Filament resources, pages, tables, actions, widgets or any Livewire component under `app/Filament/**` or `app/Livewire/**`.

## Applicability formula

- **When to apply:** any Filament Resource/Page/Action/Widget or Livewire component change.
- **Must:** treat every action and property update as a direct HTTP request; authorize on the server; keep queries eager-loaded and cheap per render.
- **Must not:** rely on `visible()`/`hidden()` for security; keep models, collections or secrets in public properties; run heavy work inside the request.
- **Done when:** authorization is inside the action, list queries have no N+1, uploads are bound to the current user, heavy work is queued.
- **If conflict:** Laravel Policies and existing project permission classes win over ad-hoc checks.

## Rules

- **Lifecycle.** Each interaction is a Livewire AJAX round-trip: the component is re-hydrated from the payload, the method runs, the whole component re-renders. Public properties are serialized to the browser and are client-tamperable: only scalars, IDs, small DTO-like arrays.
- Never put Eloquent collections, large arrays or secrets in public properties. Use `#[Computed]` (per-request memoized) or query inside the method; lock IDs with `#[Locked]`.
- **N+1.** Tables/relation managers: `->modifyQueryUsing(fn (Builder $q) => $q->with(['supplier', 'owner'])->withCount('items'))`. Columns reading `relation.name` need that relation eager-loaded. Render-time code (`getHeading()`, `getBadge()`, widgets) must not run uncached `Model::query()->count()`; use `Cache::remember` with short TTL.
- **Authorization.** `->visible()`/`->hidden()` only hide UI; the action endpoint can still be called. Inside `->action(...)` call `Gate::authorize('delete', $record)` (Policy) or `abort_unless(..., 403)`. Same for bulk actions, page `mount()` and `canAccess()`.
- **Uploads.** Handle the `TemporaryUploadedFile` from the form state of THIS component; validate mime/size. Never pick "the newest file in `livewire-tmp`": with two users the wrong file is imported.
- **Heavy work.** CSV/imports/exports: store the file, then `ImportXJob::dispatch($path, $userId)->afterCommit()`; report progress via DB/notification, not a long request.
- **Mass writes.** `Model::query()->delete()/update()` skip model events and observers (audit log, cache invalidation, file cleanup). Chunk, authorize, log explicitly, and invalidate caches; prefer soft deletes/archive for "delete all".

## Acceptable / Unacceptable

- **Properties**
  - Acceptable: `public int $orderId;` + `#[Computed] public function order(): Order {...}`.
  - Unacceptable: `public Collection $orders;` (re-serialized every round-trip).
- **Table query**
  - Acceptable: `->modifyQueryUsing(fn (Builder $q) => $q->with('supplier'))`.
  - Unacceptable: `TextColumn::make('supplier.name')` on a plain query (N+1 per row).
- **Authorization**
  - Acceptable: `Action::make('purge')->visible(fn () => $can)->action(function () { abort_unless(auth('admin')->user()?->can('delete', Card::class), 403); ... })`.
  - Unacceptable: only `->visible(fn () => $can)` with an unchecked `->action(...)`.
- **Uploads**
  - Acceptable: `$state instanceof TemporaryUploadedFile ? $state->store('imports') : throw ValidationException::withMessages(['file' => '...'])`.
  - Unacceptable: `collect(Storage::files('livewire-tmp'))->sortByDesc(lastModified)->first()`.
- **Import**
  - Acceptable: `ImportCardsJob::dispatch($path, auth()->id())`.
  - Unacceptable: parsing a 200 MB CSV inside `->action()`.

## Verification

- `rg -n "->action\(" app/Filament` then confirm each has `Gate::authorize`/`abort_unless`/Policy inside.
- `rg -n "livewire-tmp|query\(\)->(count|delete|update)\(" app/Filament` has no unreviewed hits.
- Feature test: call the action as an unauthorized user via `Livewire::test(...)->callAction(...)->assertForbidden()`; assert `DB::enableQueryLog()` count is constant for 1 vs 50 rows.
- `vendor/bin/phpstan analyse` and `vendor/bin/pint --test` pass.

## Admin screen rules (ADM-*)

Apply to any change in `app/Filament/**`, the panel provider, admin theme or admin Livewire views — even when the Vue frontend is out of scope.

- **ADM-LIFE redirects:** archive from live card → archive view; restore → live edit; force-delete → archive index; wrong password → stay; cancel → previous admin URL or index. Tests assert the redirect URL, not just success/toast.
- **ADM-SEC destructive actions:** archive/restore/wipe require the staff password + privileged role; tests for wrong password (stays) and unauthorized role (hidden/403).
- **ADM-SORT:** 1:1 attribute / `belongsTo` columns sortable; stacked cells, aggregates, JSON, computed — not sortable.
- **ADM-CARD:** view and edit share header actions (same order/labels); extras only Edit (view), Save/Restore (edit); one brand primary per mode.
- **ADM-TYPE / ADM-CHROME:** one font family and type scale from the design system; `tabular-nums` for numbers; Title Case headers; tables fit or scroll (no chewed columns, no overlapping cells); every text column in `table-fixed` wraps.
- **ADM-CMS-LIST:** sibling content resources share one list chrome helper, date format, title wrap and icon actions — start a new resource from an existing one.
- Auditors: backend (LIFE/SEC), design + visual-qa (CHROME/TYPE/CMS-LIST), qa (redirect + sort tests, admin smoke).
