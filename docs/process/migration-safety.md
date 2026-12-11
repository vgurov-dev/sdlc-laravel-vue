# Spec: `scripts/ci/check-migrations.py`

Zero-token deterministic CI gate for Laravel migrations. Python 3 stdlib only (`argparse`, `re`, `subprocess`, `pathlib`, `json`), same style as `scripts/ci/check-actions-pinned.py`: module docstring with Usage, `from __future__ import annotations`, `--self-test`, a companion `scripts/ci/test_check_migrations.py` (unittest, like `test_check_coverage.py`).

Goal: stop destructive or lock-heavy DDL from merging without a written reason. Stack assumption: Postgres (Riv/kit default), Laravel 13 `Schema` builder, plus raw `DB::statement`/`DB::unprepared`.

## 1. CLI

```
python3 scripts/ci/check-migrations.py [--changed | --all] [--base REF] [--path DIR ...]
                                       [--strict] [--format text|github|json]
                                       [--config FILE] [--self-test]
```

| Flag | Meaning |
|---|---|
| `--changed` (default) | Check only migration files **Added/Modified** vs the merge-base: `git diff --name-status --diff-filter=AM <base>...HEAD -- <path>` |
| `--all` | Check every `*.php` in `--path` (audit mode; files older than `legacy_before` are skipped, see config) |
| `--base REF` | Default resolution: `origin/$GITHUB_BASE_REF` if set, else first existing of `origin/dev`, `origin/main`. Missing ref -> exit 2 (hint: `fetch-depth: 0`) |
| `--path DIR` | Repeatable. Default `database/migrations`. Riv: `--path src/database/migrations` |
| `--strict` | Every WARN is treated as ERROR (exit 1). Plan: CI starts non-strict, flip after 2 weeks |
| `--format` | `text` (default), `github` (`::error file=...,line=...::msg`, `::warning` for WARN), `json` |
| `--config FILE` | Optional JSON, default `<root>/scripts/ci/migration-safety.json` if present (section 6) |
| `--self-test` | Run embedded fixtures from section 8, exit 0/1 |

`--changed` and `--all` together -> exit 2.

**Exit codes:** `0` no ERROR (warnings may exist; with `--strict` no findings at all) · `1` at least one ERROR (including malformed annotation) · `2` usage/environment error (bad ref, not a git repo, unreadable config, unknown flag, path missing).

Output line: `database/migrations/2026_12_11_1200_x.php:42:13: ERROR [drop-column] dropColumn on existing table "orders"; add // @migration-safety: allow drop-column reason="..."`. Final line: `check-migrations: 2 error(s), 1 warning(s) in 3 file(s)`.

## 2. Parsing model (the false-positive firewall)

Regex-on-text is enough **if** the text is prepared first. Steps per file:

1. **Mask.** Build two same-length views (offsets/line numbers stay aligned):
   - `code_view`: comments (`//`, `#` but not `#[`, `/* */`) replaced with spaces **and** string/heredoc/nowdoc bodies replaced with spaces (quotes kept). Used for all builder rules and brace matching.
   - `sql_view`: only comments blanked; strings kept. Used **only** to read the argument of `DB::statement(` / `DB::unprepared(`, found via `code_view`.
2. **Scope.** In `code_view`, find every `function down(...) {` and blank its balanced-brace body. All rules run on the remainder (`up()` plus private helpers called by `up()`, e.g. `backfillX()`). `down()` is never checked, never needs annotations.
3. **Schema blocks.** Match `Schema::[connection(...)->]create|table('name', function (...) {` and take the balanced closure body.
   - `create` body: **no column/index rules** (new empty table: `NOT NULL`, indexes, FKs are safe).
   - `table` body: column/index/lock rules apply, **unless** the table is "new": created by `Schema::create` earlier in the same file, or created in any file **Added** in the same diff (`--changed`) or earlier in the same PR. Those are treated like `create`.
4. **Statements.** Inside a `table` body split on `;` and match `$table->method(...)->chain...;` as one statement (multi-line chains stay together). Line number = the line of `$table->`.
5. **Annotations** are read from raw source comments only (section 5), never from strings.

Calibration: a prototype of steps 1-4 run on the 96 migrations in `RivProject/src/database/migrations` behaves as intended: it ignores `down()` (`dropColumn`/`dropIfExists` in `2026_12_03_150746_*` rollback not flagged), ignores `Schema::create` indexes, comments and `"ALTER TABLE ..."` inside plain strings. On `--all` it reports 64/96 files, dominated by `lock-timeout-missing` (88) which is why that rule is WARN and `legacy_before` exists.

## 3. Rules

Rule ids are lowercase-kebab and stable (they appear in annotations). Severity is `default` (non-strict).

| id | Sev | Detects (in `up()`, existing tables only unless noted) |
|---|---|---|
| `drop-column` | ERROR | `->dropColumn(`, `->dropColumns(`, `->dropConstrainedForeignId(`, `->dropTimestamps(`, `->dropSoftDeletes(`, `->dropMorphs(`, `->dropRememberToken(` |
| `drop-table` | ERROR | `Schema::drop(`, `Schema::dropIfExists(`, `Schema::dropAllTables(`, `Schema::dropAllViews(` (any scope, except table created in same file) |
| `rename-column` | ERROR | `->renameColumn(` |
| `rename-table` | ERROR | `Schema::rename(` |
| `change-column` | ERROR | `->change()` anywhere in the chain (rewrites table / type change takes ACCESS EXCLUSIVE lock) |
| `not-null-no-default` | ERROR | Column-adding method (`string, text, integer, bigInteger, unsigned*, boolean, decimal, float, double, date, dateTime, timestamp, time, json, jsonb, uuid, ulid, enum, foreignId, foreignUuid, morphs, uuidMorphs, ulidMorphs, binary, ipAddress ...`) whose chain has none of `->nullable(`, `->default(`, `->useCurrent(`, `->generatedAs(`, `->storedAs(`, `->virtualAs(`, and is not `->change()`. Auto-nullable helpers are never flagged: `timestamps`, `nullableTimestamps`, `softDeletes`, `rememberToken`, `nullableMorphs`, `nullableUuidMorphs`, `nullableUlidMorphs`. `id()`/`increments()` are never flagged (primary key on a fresh column). |
| `drop-index` | WARN | `dropIndex`, `dropUnique`, `dropPrimary`, `dropForeign`, `dropFullText`, `dropSpatialIndex` (short lock, but check query plans) |
| `index-lock` | WARN (ERROR if table in `large_tables`) | `->index(`, `->unique(`, `->fullText(`, `->spatialIndex(`, `->foreign(`, `->constrained(` on existing table: Schema builder cannot emit `CONCURRENTLY`. Fix: raw `CREATE INDEX CONCURRENTLY` + `public $withinTransaction = false;` |
| `raw-index-no-concurrently` | WARN (ERROR if table in `large_tables`) | raw SQL `CREATE [UNIQUE] INDEX` on an existing table without `CONCURRENTLY` (`IF NOT EXISTS` does not matter) |
| `concurrently-in-transaction` | ERROR | raw `CONCURRENTLY` but the class lacks `public $withinTransaction = false;` (Postgres: cannot run inside a transaction block) |
| `lock-timeout-missing` | WARN | `Schema::table`/raw `ALTER TABLE` on an existing table and no `SET lock_timeout` / `SET LOCAL lock_timeout` (or `statement_timeout`) in the file's `up()` (see accepted forms below) |
| `raw-alter-table` | ERROR if it matches `DROP`, `RENAME`, `ALTER COLUMN ... TYPE`, `SET NOT NULL`, `ADD COLUMN ... NOT NULL` without `DEFAULT`, `ADD CONSTRAINT` without `NOT VALID`; otherwise WARN | `DB::statement/unprepared` string containing `ALTER TABLE` |
| `raw-drop-table` | ERROR | `DROP TABLE`, `DROP SCHEMA`, `DROP DATABASE` in raw SQL |
| `raw-truncate` | ERROR | `TRUNCATE` in raw SQL or `DB::table(..)->truncate()` / `Model::truncate()` |
| `raw-dml-no-where` | ERROR | raw `UPDATE ... SET` or `DELETE FROM` with no `WHERE` in the same statement |
| `backfill-unbounded` | WARN | `DB::table('x')->update(` / `->delete(` chain with no `->where*(`/`->limit(`/`chunk`: one huge transaction; chunk by id instead |
| `edited-applied-migration` | WARN | `--changed` only: file status is **Modified** (migration already in base branch). Editing shipped migrations does not re-run on prod; write a new one |
| `unused-allow` | WARN | an annotation that suppressed nothing (stale) |
| `bad-annotation` | ERROR | malformed annotation (section 5) |

`lock-timeout-missing` accepted forms (any in `up()` before the first DDL): `DB::statement("SET lock_timeout = '5s'")`, `DB::statement("SET LOCAL lock_timeout = '5s'")`, `DB::unprepared("SET statement_timeout ...")`, or `// @migration-safety: allow lock-timeout-missing reason="..."`. Recommended snippet: `SET LOCAL lock_timeout = '5s'` (migrations run in a transaction, so `LOCAL` resets after commit).

## 4. Never-flag list (explicit false-positive contract)

1. Anything inside `down()`.
2. `Schema::create(...)` bodies, and `Schema::table` on a table created in the same file/diff.
3. Matches inside comments or inside string literals that are not an argument of `DB::statement`/`DB::unprepared` (e.g. `$msg = 'ALTER TABLE ...'`, log messages, docblocks).
4. `->nullable()`/`->default()` columns, and the auto-nullable helpers above.
5. `DB::table(...)->insert()/insertGetId()/upsert()` seeding (not DDL).
6. `CREATE EXTENSION ...`, `CREATE INDEX` on a table created in the same file, `DROP INDEX IF EXISTS` (that is `drop-index` WARN only if via Schema builder).
7. Files older than `legacy_before` in `--all` mode; files not under `--path`.
8. Raw `ALTER TABLE ... ADD CONSTRAINT ... NOT VALID` and `VALIDATE CONSTRAINT` (the safe 2-step pattern).

## 5. Opt-out annotation

Only in comments (`//`, `#`, `/* */`). One grammar:

```
@migration-safety: allow <rule-id>[,<rule-id>...] reason="<text>" [ticket=<KEY-123>] [expires=YYYY-MM-DD]
```

- **Scope `allow`**: applies to the same line (trailing comment) **or** the next statement (up to its `;`, skipping blank/comment lines).
- **Block scope**: `@migration-safety: begin allow <ids> reason="..."` ... `@migration-safety: end` (ends at first matching `end`; unterminated -> `bad-annotation`).
- **File scope**: `@migration-safety: allow-file <ids> reason="..."` within the first 40 lines.
- `reason` required, in double quotes, **>= 10 characters** after trim, not a placeholder (`todo`, `fixme`, `n/a`, `none`, `ok`, `-`, `...`, case-insensitive).
- `ticket` optional; in `--strict` a missing ticket on `drop-column|drop-table|rename-*|raw-truncate|raw-drop-table` -> WARN->ERROR.
- `expires` optional; after the date the allow no longer suppresses (finding returns).

**Rejected -> `bad-annotation` ERROR** (and the underlying finding stays): bare `@migration-safety: ignore`; `allow` without rule-id; unknown rule-id; wildcards `all`, `*`; missing/empty/too-short/placeholder `reason`; unquoted reason; annotation inside a string; `begin` without `end`; malformed `expires`.

## 6. Optional config `scripts/ci/migration-safety.json`

```json
{
  "paths": ["src/database/migrations"],
  "legacy_before": "2026_12_01_000000",
  "large_tables": ["products", "product_cards", "orders", "search_stats"],
  "disable_rules": []
}
```
`legacy_before`: `--all` skips files whose filename timestamp prefix is lower. `large_tables` promotes `index-lock`/`raw-index-no-concurrently` to ERROR. `disable_rules` may only contain WARN-level ids (an ERROR id there -> exit 2).

## 7. Examples

**Passing** (new table, safe column add, lock timeout, `down()` ignored):
```php
public function up(): void
{
    DB::statement("SET LOCAL lock_timeout = '5s'");
    Schema::create('card_suppliers', function (Blueprint $table): void {
        $table->id();
        $table->string('code')->unique();      // create => not flagged
    });
    Schema::table('product_cards', function (Blueprint $table): void {
        $table->string('our_article')->nullable();
        $table->unsignedInteger('per_pack')->default(1);
    });
}
public function down(): void
{
    Schema::table('product_cards', fn (Blueprint $t) => $t->dropColumn(['our_article', 'per_pack']));  // ignored
    Schema::dropIfExists('card_suppliers');                                                            // ignored
}
```

**Failing:**
```php
Schema::table('orders', function (Blueprint $table): void {
    $table->string('code');                     // ERROR not-null-no-default
    $table->dropColumn('legacy_note');          // ERROR drop-column
    $table->string('status', 20)->change();     // ERROR change-column
    $table->index('status');                    // WARN index-lock
});
DB::statement('UPDATE orders SET archived = true');   // ERROR raw-dml-no-where
// + WARN lock-timeout-missing
```

**Validly annotated:**
```php
public function up(): void
{
    DB::statement("SET LOCAL lock_timeout = '5s'");
    // @migration-safety: allow drop-column reason="legacy_note unused since 2026-10, data archived to S3" ticket=RIV-412
    Schema::table('orders', fn (Blueprint $t) => $t->dropColumn('legacy_note'));

    // @migration-safety: begin allow raw-index-no-concurrently reason="orders is empty on stand, table < 1k rows on prod"
    DB::statement('CREATE INDEX orders_status_idx ON orders (status)');
    // @migration-safety: end
}
```
**Rejected annotations:** `// @migration-safety: ignore` · `// @migration-safety: allow drop-column` (no reason) · `// @migration-safety: allow all reason="because"` · `// @migration-safety: allow drop-column reason="todo"`.

Safe index pattern (Postgres) the checker accepts without annotation:
```php
public $withinTransaction = false;   // required for CONCURRENTLY
public function up(): void
{
    DB::statement("SET lock_timeout = '5s'");
    DB::statement('CREATE INDEX CONCURRENTLY IF NOT EXISTS orders_status_idx ON orders (status)');
}
```

## 8. Self-test and CI

Self-test fixtures (inline strings, no files): every row of section 3 once failing, once annotated; section 4 items 1-8 as must-pass; each rejected annotation form. Target `unittest` coverage of masking: heredoc `<<<'SQL'`, escaped quotes, `#[Attr]` not treated as comment, nested braces in closures.

CI step (reusable workflow, needs full history):
```yaml
- uses: actions/checkout@11d5960a326750d5838078e36cf38b85af677262 # v4.4.0
  with: { fetch-depth: 0 }
- name: Migration safety gate
  working-directory: ${{ inputs.app_dir }}
  run: python3 scripts/ci/check-migrations.py --changed --path database/migrations --format github
```
(`scripts/ci/` lives at kit root; adjust the path for Riv where the app is under `src/`.) Trigger on `pull_request` for `paths: ['**/database/migrations/**']`. Cost: 0 LLM tokens; auditors receive only the script output.
