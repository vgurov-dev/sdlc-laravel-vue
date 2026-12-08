# Admin panel screens — process gates

Durable rules for **admin list/card** work (written against a Filament admin; the IDs apply to any server-rendered admin panel). The public Vue site still uses recipes + the `Ui*` kit.

> **Kit note.** Names of helper classes (`AdminListTableChrome`, `DisplayTimezone`, `AdminColumnWrap`, `AdminIconRecordActions`, `RemembersPreviousAdminUrl`), test names and smoke ids are **placeholders** for the equivalent helpers/tests in your project. Pick **one etalon list** (a registry screen the team agrees is "correct"); the glyph/chew checks are measured against it. Delete this file if the project has no admin panel.

These classes of defects repeat when they are not first-class process IDs and reach PO eye: card **lifecycle redirects**, **visual chrome**, **font/type** drift. This file makes them IDs.

## When this file applies

Any change under `app/Filament/**` (or your admin panel directory), the admin panel provider, admin theme CSS, or admin Livewire views — even when `scope_overrides.frontend: skipped`.

`frontend: skipped` means **Vue triad N/A**. It does **not** skip design-auditor / visual-qa / `browser_smoke` for the admin panel.

## ADM-LIFE — record lifecycle redirects

Soft-delete / restore / wipe / cancel must hop to a **named** next screen. «Action succeeded» on the same URL is a fail.

| Event | Next screen |
| --- | --- |
| Archive from **live view/edit** | Archive **view** of the same record |
| Restore from **archive view** | Live **edit** of the same record |
| Force-delete («delete all») | Archive **index** (never a catch-all 404) |
| Wrong password | **Stay** on the same card |
| **Cancel** on view/edit | Previous admin URL (e.g. a `RemembersPreviousAdminUrl` trait) or resource index |

**Must (backend-generator / qa-generator):** PHPUnit asserts the **redirect URL** (`assertRedirect` / Livewire `assertRedirect`), not only `assertSuccessful` or a toast.

**Must (backend-auditor / qa-auditor):** reject if a new SoftDeletes resource has card actions without ADM-LIFE rows.

List row actions may stay on the list. Cards may not.

## ADM-TYPE — typography / fonts

SSOT: `docs/platform/design-system/foundations/typography.md` (create in your design system).

| Surface | Rule |
| --- | --- |
| Public site | One UI font family (`--font-sans`), self-hosted. No stray second UI font. |
| Admin panel | Same family via the admin theme; do not mix a second UI font on lists/cards. |
| Scale | Page / section / card / body / label / meta from the typography table. Sibling headers on one list share **one** size + weight. |
| Numbers | Prices, qty, dates in tables: `tabular-nums`. |
| Headers | Title Case (guarded by a PHPUnit label-case test over all admin tables). |

**Hunt (visual-qa-reviewer):** computed `font-family` / `font-size` / `font-weight` on thead vs first body row vs sibling resource. Mixed families or a one-off `text-[Npx]` on a P0 header → visual `reject`.

This is **not** UX-CR-07 (glyph parallel). Type is a separate fail.

## ADM-CHROME — visual (already in skills)

Keep using, do not collapse:

- UX-CR-07 header∥cell + glyphDx ≤ 2px (etalon list)
- Tables in full or `overflow-x` (`assertTableNotChewed` helper)
- 1 word = 1 header line, max 3 stacked levels
- Wrap budgets (email 15ch, city 30ch)
- Overlay hunt on cards **and** custom Blade `table-fixed` modals
- Every text column in a `table-fixed` admin table wraps (`overflow-wrap` + `overflow: hidden`). Do not oracle only the originally reported pair of columns — check every column.
- Smoke check for overlay: adjacent `td` `boundingBox` must not overlap (not CSS class presence alone)

What this file adds: **ADM-TYPE** plus **ADM-LIFE**. Layout-only checks still miss font drift and wrong next-screen.

## ADM-CMS-LIST — sibling content lists

Glyph/chew on the etalon list is not enough. A wave that adds or restyles an admin resource in a CMS-like navigation group (news, pages, menu, vacancies…) must hunt **those siblings together** before PO eye.

| Must match across the group | May differ (domain) |
| --- | --- |
| Shared list-table chrome helper (striped, session persist, glyph-parallel class) | Column *set* |
| Dates via a display-timezone helper (one format) — not raw framework `dateTime()` | Create/Delete availability |
| Title wrap via a shared column helper; Title Case headers | Extra row action («Open on site») |
| Icon record actions | Default sort |
| Updated column label (one wording) | Published-at vs updated-at as the primary date |

**Must (design-planner / visual-qa-reviewer):** screenshots of **two CMS lists + one sibling** on the same verdict. Rhythm/type/date-format drift = `reject`, not a PO find.

**Must (backend-generator):** do not invent a second table chrome for a new CMS resource; start from an existing content resource and delete domain extras, do not restyle.

## ADM-CARD — view vs edit header actions

Default: **the same named header actions on view and edit**, same order, same labels/colors.

Allowed extras without a PO waiver:

| Mode | Extra |
| --- | --- |
| View | **Edit** action — already on the card |
| Edit | **Save** (sticky primary) and **Restore** when the record is trashed |

Anything else that appears on one mode and not the other (related-record shortcuts, archive/wipe) needs an **explicit PO waiver**. Otherwise copy it to both modes. View and edit of the same record must not drift.

Shared header actions that are not the mode extra stay **gray** so each mode keeps **one** brand primary (view = Edit, edit = Save). Danger (archive/wipe) is not a second primary.

## ADM-SORT — list sort

| Column | Sort |
| --- | --- |
| 1:1 mapped attribute or `belongsTo` field | `sortable()` |
| Stacked **cell** (number+date, name+login+id, sum+qty, method+address) | **not** sortable until PO says |
| Aggregate / JSON / computed (`*_count`, `stats.*`, `account`) | not sortable |
| Etalon-list stacks | KEEP unsorted (`sortable(false)`) |

Stacked **header labels** on a single field (`ID` / `client`) may still sort.

## ADM-SEC — destructive admin actions

Maps to `application-security-gate` (A01 / A07). Architecture-auditor **and** backend-auditor both fill SEC-* when the wave mutates clients/orders/staff.

| Rule | Check |
| --- | --- |
| Archive / restore / wipe | Account password of the signed-in staff member |
| Who | Supervisor + Admin only (adapt to your roles: e.g. manager can view lists and change order status — no archive/restore/wipe, no journal) |
| Negative tests | Wrong password stays; unauthorized role action hidden / 403 |

## Auditor set (admin UI wave)

Minimum before PO eye:

| Role | Why |
| --- | --- |
| `backend-auditor` | Admin panel + ADM-LIFE + ADM-SEC |
| `design-auditor` | Recipe rows for **admin** P0 (not Vue-only) |
| `visual-qa-reviewer` | ADM-CHROME + ADM-TYPE + ADM-CMS-LIST live |
| `qa-auditor` | Redirect URL tests + sort 1:1 pack + smoke for admin |
| `runtime-auditor` | Compose health |
| `architecture-auditor` | ADM-SEC / OWASP when authz or destructive actions change |
| On-demand `security-review` | Same as architecture SEC, extra pass when PO asks |

`frontend-auditor` only if `src/resources/js/**` is in the wave.

## Targeted regression pack (run on the integration branch)

Prefer existing PHPUnit over new suites. Pack ids:

| ID | What |
| --- | --- |
| IT-ADM-LIFE-* | Archive / restore / wipe / cancel redirects |
| IT-ADM-SORT-* | 1:1 sortable; stacks not |
| IT-ADM-SEC-* | Password + role matrix |
| SM-ADM-ACC-* | Glyph + chew smoke over all admin lists |
| SM-ADM-TYPE-* | *(gap by default)* font-family/size hunt — add when PO asks for new tests |

Do **not** “fix” red tests without an explicit PO command. Signal name + log + this-PR vs pre-existing.
