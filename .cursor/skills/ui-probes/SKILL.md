---
name: ui-probes
description: Deterministic UI checks that replace subjective visual review — token/heading static lint (ui-static-lint.py) and Playwright DOM probes (headings, clipped/spilled text, page scroll, overlaps, links, focus rings, row heights, CTA wrap, chewed tables) plus axe-core over routes × states × viewports. Blocking for frontend-auditor (UIP-01…04) and the first step of visual-qa-gate.
---

# UI Probes

Principle: anything measurable is a script, not an opinion. Vision/LLM review runs **after** probes are green and can never upgrade a red probe.

## Two layers

| Layer | Command | Catches |
| --- | --- | --- |
| Static (PR diff, no stand) | `python3 scripts/ci/ui-static-lint.py --changed origin/dev` | TOK-01…05 raw hex/rgb, Tailwind `[#…]`/`[13px]`, static `style=` px, raw px spacing; HDG-01 two `<h1>` in a page, HDG-02 skipped heading level |
| Live (compose stand) | `cd <tests>/ui-probes && APP_URL=… npx playwright test` (template `templates/laravel-app/tests/ui-probes/`) | `headings`, `overflow` (clip/spill, long-text), `page-scroll`, `overlap` of `[data-ui]` regions, `links` (≥400, `download="true"`, tel/mailto stripped), `focus` (none/double/composite ring), `row-heights`, `cta-line`, `tables` (chewed), axe serious/critical + `heading-order` + `page-has-heading-one` |

Optional screenshot baseline: `UI_PROBES_SCREENSHOTS=1` → `toHaveScreenshot` per route/state/viewport (diff ratio 1%).

## Inputs

- Routes × states from `docs/modules/<module>/increments/<NNN>/brief.md` § UX states (`ui-states`) → `ui-probes.routes.json`.
- Viewports 390/768/1280/1440; stress fixtures (empty / many / long-text / error) from the seeder named in the design stress matrix (`design-spec`).
- `data-ui` ids from the screen recipe — selectors and findings key on them.

## Opt-outs (reviewable in diff, reason mandatory)

`ui-lint-ignore: <reason>` comment; `data-ui-truncate="<reason>"` (full text must be in `title`/`aria-label`); `data-ui-overlay="<reason>"`. An opt-out without a reason is a finding.

## Who runs what

| Role | Rows |
| --- | --- |
| `frontend-generator` | runs both layers before handoff; attaches `ui-probes-report.json` |
| `frontend-auditor` | UIP-01 static lint exit 0 · UIP-02 heading rules green · UIP-03 live probes report all-empty for every route×state×viewport · UIP-04 state matrix covered (`ui-states`) |
| `visual-qa-reviewer` | re-runs live probes on the release candidate; red → verdict `reject` without further review |
| CI | static layer on every PR touching `src/resources/**`; live layer in the visual job when the stand is available |

## Must not

- Mark a probe `n/a` because "it looks fine"; edit probe thresholds in the same PR that fails them.
- Treat axe `moderate` noise as blocking beyond `heading-order` / `page-has-heading-one` (keep the gate stable).

Template self-test: `bash scripts/ci/ui-probes-selftest.sh` (known-good / known-bad fixture pages).
