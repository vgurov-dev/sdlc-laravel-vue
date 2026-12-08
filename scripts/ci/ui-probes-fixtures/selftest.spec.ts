// Self-test of templates/laravel-app/tests/ui-probes/probes.ts on known-good / known-bad pages.
import { test, expect } from '@playwright/test';
import { runProbes, ALL_PROBES } from './probes';

test('good page: all probes green', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 900 });
  await page.goto('/good.html');
  const f = await runProbes(page);
  expect(f, JSON.stringify(f, null, 1)).toEqual([]);
});

test('bad page: every probe fires', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await page.goto('/bad.html');
  const f = await runProbes(page);
  const fired = new Set(f.map((x) => x.probe));
  const missing = ALL_PROBES.filter((p) => !fired.has(p));
  expect(missing, JSON.stringify(f, null, 1)).toEqual([]);
  const msgs = f.map((x) => x.message).join('\n');
  for (const needle of ['exactly 1 visible h1', 'level skipped', 'empty h2', 'clipped horizontally', 'spills out', 'horizontal page scroll', 'regions overlap', '-> 404', 'phone without tel', 'download="true"', 'double focus ring', 'no visible focus', 'different heights', 'table chewed']) {
    expect(msgs).toContain(needle);
  }
  expect(msgs).toMatch(/CTA (icon sits above|label wraps)/);
});
