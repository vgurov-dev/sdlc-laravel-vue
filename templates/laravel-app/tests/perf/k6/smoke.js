// k6 smoke: 1 VU, ~30 s, key pages answer fast and without errors. Run by reusable-k6.yml against STAND_URL.
// Env: STAND_URL (required), TARGET_P95_MS (default 500), MAX_ERROR_RATE (default 0.01). Never prod.
import http from 'k6/http';
import { check, sleep } from 'k6';

const BASE = (__ENV.STAND_URL || 'http://localhost:8080').replace(/\/$/, '');
const P95 = Number(__ENV.TARGET_P95_MS || 500);
const ERR = Number(__ENV.MAX_ERROR_RATE || 0.01);

// TEMPLATE: list the routes from the contract / acceptance smoke-spec.
const PATHS = ['/up', '/'];

export const options = {
    vus: 1,
    duration: '30s',
    thresholds: {
        http_req_duration: [`p(95)<${P95}`],
        http_req_failed: [`rate<${ERR}`],
        checks: ['rate>0.99'],
    },
};

export default function () {
    for (const path of PATHS) {
        const res = http.get(`${BASE}${path}`, { tags: { name: path } });
        check(res, { [`${path} is 2xx`]: (r) => r.status >= 200 && r.status < 300 });
    }
    sleep(1);
}
