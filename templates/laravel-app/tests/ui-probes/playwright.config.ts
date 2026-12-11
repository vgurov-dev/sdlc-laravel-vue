import { defineConfig } from '@playwright/test';

// ui-probes: run against the compose stand (APP_URL) after `npm run build` + stress seeder.
export default defineConfig({
  testDir: '.',
  testMatch: /ui-probes\.spec\.ts$/,
  fullyParallel: true,
  reporter: [['list'], ['json', { outputFile: 'test-results/ui-probes-playwright.json' }]],
  use: {
    baseURL: process.env.APP_URL || 'http://localhost:8080',
    locale: 'ru-RU',
  },
  snapshotPathTemplate: '{testDir}/__screenshots__/{arg}{ext}',
});
