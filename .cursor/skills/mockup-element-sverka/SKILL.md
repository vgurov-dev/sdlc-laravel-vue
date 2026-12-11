---
name: mockup-element-sverka
description: Element-by-element live vs mockup pack comparison for the public site/account (Vue/Inertia). Activate for visual-qa-reviewer (and frontend-auditor self-check) when the increment cites a versioned mock pack (mockups/vN). Fail closed if any labeled mock element is unscored. Do not pass on fold-similarity. Skip admin-only waves and increments with no mock pack. OPTIONAL — delete if the project has no mock packs.
---

# Mockup element sverka («сверка» = element-by-element reconciliation)

> **Kit note.** Generalized from a project that ran several mock-acceptance rounds. Concrete page names, ids and copy were replaced by placeholders such as `<page>` / `<ELEMENT-ID>`; the miss classes and the workflow are unchanged. Replace the examples with your own as you collect lessons (see `skill-factory`).

## Role and responsibility

- Roles: `visual-qa-reviewer` (verdict), `frontend-auditor` (self-check before approve).
- Scope: Vue/Inertia public site + account screens that have files under `docs/epic/<epic>/plans/design-generator/mockups/`.
- Goal: one pass names **every labeled mock element** vs live. Fold screenshots and UX-CR tables are not a substitute.

## When to activate

- Increment has a mock pack (`mockups/vN/`) **and** UI is in scope.
- PO asked for mock acceptance, re-sverka, or «сверить с макетами».
- Skip: bootstrap, admin-only, no mock files, backend-only.

## Why earlier passes miss things (do not repeat)

| Miss class | What the reviewer did | What the mock required |
| --- | --- | --- |
| Page-level fold | «screen looks similar» / a few folders sampled | Every labeled control, heading, icon, thead glyph |
| Icon existence | «a link icon exists» | Glyph identity from **this** mock crop, not «an icon exists» |
| Wrong-slot icon | accepted screen A's icon on screen B because "an icon is there" | Each screen's mock crop defines its own glyph; reusing one SVG across screens with different crops = **miss** |
| Below-fold asset | scored the fold only | Crop the **full** page mock, not only `-fold`; a leftover previous-generation illustration in a below-fold slot = **miss** |
| Boolean HTML attr | never clicked Save/Download | `download="true"` becomes the filename `true` |
| Type | CTA height / chew only | Titles, thead, section headings vs mock (size/weight/color/transform/underline) |
| Extra live chrome | ignored | A live H1 the mock does not have = **drift** |
| n/a-data | zero rows → skipped the card | Seed a fixture (e.g. a cancellable order), then score |
| Wrong etalon | copied thead style from an old screen | The mock wins chrome (e.g. sentence case, muted) |
| Protocol href | scored sticky «Call»/«Write» as present | Inertia `Link` strips `tel:` / `mailto:` / `https:` → in-app 404. **Click** the CTA and read live `href` (must start with the scheme) |
| Double focus ring | scored "outline token exists" | Design-token `outline` **plus** Tailwind `focus-visible:ring-*` `box-shadow`. Computed `:focus-visible` must have **no** ring in `box-shadow` |
| Composite focus | scored field and button separately | Parent `:focus-within` paints a second ring when the child is focused. Focus the **button** and the **field** as two rows |
| `display:none` slider | scored «slider exists / autoplay» | `v-show` / `.hidden` kills opacity crossfade. Capture t=0 / 150 / 300 / 450 ms; fail instant swap |
| Photo contrast | scored photo present | Light photo + white type without a scrim / placeholder. Contrast of text zone ≥ 4.5:1; empty photo ≠ blank rectangle |
| Empty submit | didn't click empty «Search» | `router.get` with no value still leaves the page. Empty submit must stay, show error, red field |
| Tooltip vs caption | scored extra copy as match | Mock tooltip (`title`) vs always-visible caption = **drift** |
| Narrow-viewport wrap | desktop tabs only | `flex-wrap` tablist on 390px. Score 390: one row + overflow-x, not 2–3 lines |
| Inline title glue | scored both links present | Inline heading + sibling «Read more» concatenates. Title must be `block` |
| Count vs quantity | scored the label | "Items" = line count ≠ total quantity (pieces). Seed a multi-line fixture and read the number |
| Danger white-on-white | didn't open the modal | Outline `danger` on a white footer is invisible. Open the confirm dialog and score the filled confirm |
| Confirmation unclicked | «button exists» | Destructive / cancel CTAs: open the dialog, then score. Unopened = unscored |
| Cookie banner | scored banner present | Label and shadow token as mock |

## Dual SSOT (do not collapse)

| Layer | Winner | Example |
| --- | --- | --- |
| Chrome (type, icon, radius, extra headings) | **mock file of this pack** | download glyph, thead case, underline under the query title |
| Generation / version of an element (icon set, illustration) | **same pack as the mock** | the new-generation asset wins over a leftover old-generation one. «An icon exists» is not match. Chrome fix toward the mock |
| Logic (query param name, similar-items matching rule, guest POST, column set as FR) | **FR / ТЗ** | do not recode FR toward the picture |

Tag logic conflicts `n/a-logic-fr` + one line in `plans/design-auditor/fr-vs-mock-conflicts.md`.

## Workflow (one folder, no pause)

1. **List mock files** in the folder (`*.webp` / `*.png` / `*-fold.*`). Convert WebP → PNG if the reader cannot decode WebP (`ffmpeg` or Pillow). Missing conversion is not an excuse to skip.
2. **Inventory** every labeled element on the mock (classes below). Write the list **before** looking at live. Empty inventory → `reject`.
3. Open the matching live URL (set the cookie-consent cookie your app uses so the banner does not cover the page). Same viewport as the filename (`1440` / `390`).
4. Score **each** inventory row: `match` | `drift` | `miss` | `extra` (live-only) | `n/a-logic-fr` | `n/a-data` (only after a fixture attempt).
5. Measure text (`getComputedStyle`): `font-family`, `font-size`, `font-weight`, `color`, `text-transform`, `letter-spacing`, `text-decoration`. Fail when size Δ > 2px, weight class differs, or transform differs from the mock.
6. Icons: crop mock glyph vs live `img`/`svg`/`currentColor`. Fail when the **kind** differs. Same SVG on two screens is a miss if the mock crops differ.
6b. **Generation match (every screen, including below the fold):** the live file path / sha256 / drawing style must be the **same generation as the mock pack**. Score from the **full** page mock, not only `-fold`. Mismatch → `miss`; **fix live toward the mock** (chrome). FR still wins logic.
7. Click every control **and** check CTA lines (UX-CR-08). Click downloads: `a[download]` value must be empty or a real filename, **never** `true` / `false`.
7b. **Protocol CTAs:** sticky/tel/mail/https buttons — click and assert live `href` starts with `tel:` / `mailto:` / `https:`. A visible label with a bare number `href` is a **P0 miss**.
7c. **Focus:** Tab through topbar, navbar, search field, submit, footer. Fail if `:focus-visible` has both `outline` and a `box-shadow` ring, or if a parent `:focus-within` paints a second ring.
7d. **Empty + destructive:** submit the empty search form (must stay); open account-delete and order-cancel dialogs (must click to score).
7e. **390px tablists / sliders:** no wrap into 2–3 rows; no `display:none` swap where the mock crossfades.
8. Extra live headings/blocks not on the mock = `drift` (not «bonus»).
9. Next file in the folder, then next folder. No pause. After the pack: gap-list → generators, no PO ask.

## Element classes (must inventory)

| Class | Examples | Measure |
| --- | --- | --- |
| E-HEAD | page H1, result-count heading, "related items" heading, order title | family/size/weight/color/underline |
| E-THEAD | list/table headers of each table | transform, color, weight, hairline, no extra background unless the mock has it |
| E-ICON | download glyphs, nav icons, below-fold feature icons | glyph identity **per mock file**; path generation; crop from the **full** mock when below the fold |
| E-FILE | download buttons | `download` attr, suggested filename, size label |
| E-META | order meta blocks, status pill, tabs, breadcrumb | structure vs mock, not only copy |
| E-EXTRA | live-only H1/lead | drift |
| E-CTA | primary/secondary CTAs, call/write CTAs | UX-CR-08 + variant (fill vs outline) as mock + **live href scheme** for tel/mailto/https |
| E-FOCUS | topbar, navbar, composite field+button, content sections | one ring; no section `tabindex=0`; composite `:focus-within` is its own row |
| E-MOTION | news/slider blocks | opacity crossfade vs `v-show`/`hidden`; autoplay ms vs mock |
| E-ALT | category photos, logo | non-empty alt as mock; logo alt = brand name, not the raw `APP_NAME` |

Keep a per-project list of **mandatory rows for the next verdict** (the previous round's lessons), e.g. in `docs/epic/<epic>/plans/design-auditor/mockup-sverka-checklist.md`, each as `<ELEMENT-ID> | mock | live fail if`.

## Verdict

- Any P0 `miss` / `drift` on E-* → overall `reject`.
- Unscored mock element → `reject` (fail closed).
- `n/a-data` without naming the fixture that was tried → `reject`.
- Page-level «consistent» with an empty inventory → `reject`.

Write rows into `plans/qa-planner/visual-verdict.md` **and** a gap-list. Do not replace UX-H/UX-CR; this pack is additional.

## Must

- Convert WebP when needed; read the mock pixels, not only the spec sentence.
- Inventory before live.
- Score extras (live-only).
- Click download and read the `download` attribute.

## Must not

- Pass because the fold «looks close».
- Pass a leftover **previous-generation** asset because the slot is filled.
- Use an old screen's thead style as the etalon when the mock differs.
- Skip account/order because the smoke user has 0 orders — seed, then score.
- Recode FR logic toward the mock (query param names, matching rules, guest flows, CMS-HTML fields stripped to mock-only copy).

## Done when

- Every mock file in the named pack has an inventory + per-element scores.
- The project's mandatory rows from the previous round are scored with evidence paths.
- Gap-list distinguishes chrome vs `n/a-logic-fr` vs uncovered-test.
- Overall `reject` if any P0 chrome `miss`/`drift` remains.

## References

- `.cursor/skills/visual-qa-gate/SKILL.md` (still required; this skill fills the public-site hole)
- `.cursor/skills/ux-heuristic-audit/SKILL.md` (UX-CR-08)
