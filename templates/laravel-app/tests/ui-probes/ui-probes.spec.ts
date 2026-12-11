/**
 * ui-probes spec: routes x states x viewports -> deterministic probes + axe + optional screenshot baseline.
 * Input: ui-probes.routes.json (copy ui-probes.routes.example.json). Report: test-results/ui-probes-report.json.
 * Skill: .cursor/skills/ui-probes/SKILL.md
 */
import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';
import * as fs from 'node:fs';
import * as path from 'node:path';
import { runProbes, ALL_PROBES, type Finding, type ProbeName } from './probes';

type RouteSpec = {
  name: string;
  path: string;
  states?: Record<string, string>; // state -> path (fixture-backed URL), default {default: path}
  probes?: ProbeName[];
  skipProbes?: ProbeName[];
  screenshot?: boolean;
};
type Config = { viewports?: number[]; routes: RouteSpec[]; axeTags?: string[] };

const cfgPath = process.env.UI_PROBES_ROUTES || path.join(__dirname, 'ui-probes.routes.json');
const cfg: Config = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
const viewports = cfg.viewports ?? [390, 768, 1280, 1440];
const reportPath = process.env.UI_PROBES_REPORT || path.join(process.cwd(), 'test-results', 'ui-probes-report.json');
const partsDir = path.join(path.dirname(reportPath), 'ui-probes-parts');

// Each test writes its own part (parallel-safe); every worker re-merges all parts on exit.
test.afterAll(() => {
  if (!fs.existsSync(partsDir)) return;
  const merged: Record<string, Finding[]> = {};
  for (const f of fs.readdirSync(partsDir).sort()) {
    Object.assign(merged, JSON.parse(fs.readFileSync(path.join(partsDir, f), 'utf8')));
  }
  fs.writeFileSync(reportPath, JSON.stringify(merged, null, 2));
});

for (const route of cfg.routes) {
  const states = route.states ?? { default: route.path };
  for (const [state, url] of Object.entries(states)) {
    for (const width of viewports) {
      const id = `${route.name}@${state}@${width}`;
      test(`ui-probes ${id}`, async ({ page }) => {
        await page.setViewportSize({ width, height: 900 });
        await page.goto(url, { waitUntil: 'networkidle' });
        const names = (route.probes ?? ALL_PROBES).filter((p) => !(route.skipProbes ?? []).includes(p));
        const findings = await runProbes(page, names);
        const axe = await new AxeBuilder({ page })
          .withTags(cfg.axeTags ?? ['wcag2a', 'wcag2aa', 'best-practice'])
          .analyze();
        for (const v of axe.violations) {
          const blocking = ['serious', 'critical'].includes(v.impact ?? '') || ['heading-order', 'page-has-heading-one'].includes(v.id);
          if (!blocking) continue;
          findings.push({ probe: `axe:${v.id}`, severity: 'error', selector: v.nodes.map((n) => n.target.join(' ')).slice(0, 3).join(', '), message: v.help });
        }
        fs.mkdirSync(partsDir, { recursive: true });
        fs.writeFileSync(path.join(partsDir, `${id.replace(/[^\w@.-]/g, '_')}.json`), JSON.stringify({ [id]: findings }));
        if (route.screenshot && process.env.UI_PROBES_SCREENSHOTS === '1') {
          await expect(page).toHaveScreenshot(`${route.name}-${state}-${width}.png`, { fullPage: true, maxDiffPixelRatio: 0.01 });
        }
        const errors = findings.filter((f) => f.severity === 'error');
        expect(errors, errors.map((f) => `${f.probe} ${f.selector}: ${f.message}`).join('\n')).toEqual([]);
      });
    }
  }
}
