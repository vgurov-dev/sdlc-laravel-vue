// k6 load: ramp to the NFR target (docs/arch/nfr-profile.md) and hold. Run by reusable-k6.yml (script: load).
// Env: STAND_URL, TARGET_P95_MS (default 800), MAX_ERROR_RATE (default 0.01), TARGET_VUS (default 20).
// Runs only against an ephemeral stand on the dev server — never production.
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE = (__ENV.STAND_URL || 'http://localhost:8080').replace(/\/$/, '');
const P95 = Number(__ENV.TARGET_P95_MS || 800);
const ERR = Number(__ENV.MAX_ERROR_RATE || 0.01);
const VUS = Number(__ENV.TARGET_VUS || 20);

export const options = {
    scenarios: {
        ramp: {
            executor: 'ramping-vus',
            startVUs: 0,
            stages: [
                { duration: '1m', target: VUS },
                { duration: '3m', target: VUS },
                { duration: '30s', target: 0 },
            ],
        },
    },
    thresholds: {
        http_req_duration: [`p(95)<${P95}`],
        http_req_failed: [`rate<${ERR}`],
    },
};

// TEMPLATE: weighted user journey (list -> detail -> search). Seed data: StressFixturesSeeder (many).
export default function () {
    const list = http.get(`${BASE}/`, { tags: { name: 'home' } });
    check(list, { 'home 2xx': (r) => r.status >= 200 && r.status < 300 });
    sleep(Math.random() * 2 + 1);
}
