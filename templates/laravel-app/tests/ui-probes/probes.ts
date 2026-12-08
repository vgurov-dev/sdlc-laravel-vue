/**
 * ui-probes — deterministic DOM probes for Vue/Inertia pages (Playwright).
 * Skill: .cursor/skills/ui-probes/SKILL.md
 *
 * Every probe returns Finding[]; an empty array means green. Probes never judge
 * taste — only measurable defects: heading structure, clipped/spilled text,
 * horizontal scroll, overlapping regions, broken links, focus rings, row
 * heights, wrapped icon CTAs and chewed tables.
 *
 * Opt-outs are explicit attributes in the markup (reviewable in diff):
 *   data-ui-truncate="<reason>"  intentional clipping (must still expose full text via title/aria-label)
 *   data-ui-overlay="<reason>"   intentional overlap (badges, sticky headers)
 */
import type { Page } from '@playwright/test';

export type Finding = {
  probe: string;
  severity: 'error' | 'warn';
  selector: string;
  message: string;
};

export type ProbeName =
  | 'headings'
  | 'overflow'
  | 'page-scroll'
  | 'overlap'
  | 'links'
  | 'focus'
  | 'row-heights'
  | 'cta-line'
  | 'tables';

export const ALL_PROBES: ProbeName[] = [
  'headings',
  'overflow',
  'page-scroll',
  'overlap',
  'links',
  'focus',
  'row-heights',
  'cta-line',
  'tables',
];

/** Shared in-page helpers, injected once per probe run. */
const DOM_HELPERS = `
  window.__uip = window.__uip || {
    sel(el) {
      if (!el || el.nodeType !== 1) return '?';
      const ui = el.getAttribute('data-ui');
      if (ui) return '[data-ui="' + ui + '"]';
      if (el.id) return '#' + el.id;
      const parts = [];
      let cur = el;
      for (let i = 0; cur && cur.nodeType === 1 && i < 4; i++) {
        let p = cur.tagName.toLowerCase();
        const cls = (cur.getAttribute('class') || '').trim().split(/\\s+/).filter(Boolean).slice(0, 2);
        if (cls.length) p += '.' + cls.join('.');
        parts.unshift(p);
        const pu = cur.parentElement && cur.parentElement.getAttribute('data-ui');
        if (pu) { parts.unshift('[data-ui="' + pu + '"]'); break; }
        cur = cur.parentElement;
      }
      return parts.join(' > ');
    },
    visible(el) {
      const cs = getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden' || Number(cs.opacity) === 0) return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    },
    ownText(el) {
      let t = '';
      for (const n of el.childNodes) if (n.nodeType === 3) t += n.textContent;
      return t.trim();
    },
    optedOut(el, attr) {
      return !!el.closest('[' + attr + ']');
    },
  };
`;

async function inject(page: Page): Promise<void> {
  await page.addScriptTag({ content: DOM_HELPERS });
}

/** Exactly one visible h1, no skipped levels (h2 -> h4), no empty headings. */
export async function probeHeadings(page: Page): Promise<Finding[]> {
  await inject(page);
  return page.evaluate(() => {
    const u = (window as any).__uip;
    const out: any[] = [];
    // "Rendered" (not display:none / visibility:hidden) — an empty h2 has zero height but still reaches screen readers.
    const rendered = (el: Element) => {
      const cs = getComputedStyle(el);
      return cs.display !== 'none' && cs.visibility !== 'hidden' && !el.closest('[hidden],[aria-hidden="true"]');
    };
    const hs = Array.from(document.querySelectorAll('h1,h2,h3,h4,h5,h6,[role="heading"]')).filter(rendered);
    const level = (h: Element) =>
      h.getAttribute('role') === 'heading' ? Number(h.getAttribute('aria-level') || 2) : Number(h.tagName[1]);
    const h1 = hs.filter((h) => level(h) === 1 && u.visible(h));
    if (h1.length !== 1) {
      out.push({ probe: 'headings', severity: 'error', selector: 'h1', message: `expected exactly 1 visible h1, found ${h1.length}` });
    }
    let prev = 0;
    for (const h of hs) {
      const l = level(h);
      if (!(h.textContent || '').trim()) {
        out.push({ probe: 'headings', severity: 'error', selector: u.sel(h), message: `empty h${l}` });
      }
      if (prev && l > prev + 1) {
        out.push({ probe: 'headings', severity: 'error', selector: u.sel(h), message: `heading level skipped: h${prev} -> h${l}` });
      }
      prev = l;
    }
    return out;
  });
}

/** Clipped text (overflow hidden + content wider/taller) and text spilling out of its container. */
export async function probeOverflow(page: Page): Promise<Finding[]> {
  await inject(page);
  return page.evaluate(() => {
    const u = (window as any).__uip;
    const out: any[] = [];
    const all = Array.from(document.body.querySelectorAll('*')) as HTMLElement[];
    for (const el of all) {
      if (!u.visible(el) || ['SCRIPT', 'STYLE', 'svg', 'SVG'].includes(el.tagName)) continue;
      const text = u.ownText(el);
      if (!text) continue;
      const cs = getComputedStyle(el);
      const clipsX = ['hidden', 'clip'].includes(cs.overflowX);
      const clipsY = ['hidden', 'clip'].includes(cs.overflowY);
      const truncOk =
        u.optedOut(el, 'data-ui-truncate') ||
        (cs.textOverflow === 'ellipsis' && (el.title || el.getAttribute('aria-label'))) ||
        cs.webkitLineClamp !== 'none' && cs.webkitLineClamp !== '' && (el.title || el.getAttribute('aria-label'));
      if (clipsX && el.scrollWidth > el.clientWidth + 1 && !truncOk) {
        out.push({ probe: 'overflow', severity: 'error', selector: u.sel(el), message: `text clipped horizontally (${el.scrollWidth}>${el.clientWidth}px): "${text.slice(0, 40)}"` });
        continue;
      }
      if (clipsY && el.scrollHeight > el.clientHeight + 1 && !truncOk) {
        out.push({ probe: 'overflow', severity: 'error', selector: u.sel(el), message: `text clipped vertically (${el.scrollHeight}>${el.clientHeight}px): "${text.slice(0, 40)}"` });
        continue;
      }
      // Spill: own text box wider than the element box while overflow is visible (long unbroken tokens).
      if (!clipsX && el.scrollWidth > el.clientWidth + 1 && el.clientWidth > 0 && cs.display !== 'inline') {
        if (!u.optedOut(el, 'data-ui-truncate')) {
          out.push({ probe: 'overflow', severity: 'error', selector: u.sel(el), message: `text spills out of its box (${el.scrollWidth}>${el.clientWidth}px): "${text.slice(0, 40)}"` });
        }
      }
    }
    return out;
  });
}

/** The page itself must not scroll horizontally at this viewport. */
export async function probePageScroll(page: Page): Promise<Finding[]> {
  const r = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, iw: window.innerWidth }));
  return r.sw > r.iw + 1
    ? [{ probe: 'page-scroll', severity: 'error', selector: 'html', message: `horizontal page scroll: scrollWidth ${r.sw} > viewport ${r.iw}` }]
    : [];
}

/** Sibling [data-ui] regions must not paint over each other. */
export async function probeOverlap(page: Page): Promise<Finding[]> {
  await inject(page);
  return page.evaluate(() => {
    const u = (window as any).__uip;
    const out: any[] = [];
    const els = (Array.from(document.querySelectorAll('[data-ui]')) as HTMLElement[]).filter(
      (e) => u.visible(e) && !u.optedOut(e, 'data-ui-overlay'),
    );
    for (let i = 0; i < els.length; i++) {
      for (let j = i + 1; j < els.length; j++) {
        const a = els[i], b = els[j];
        if (a.contains(b) || b.contains(a)) continue;
        const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
        const w = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left);
        const h = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);
        if (w > 2 && h > 2) {
          out.push({ probe: 'overlap', severity: 'error', selector: `${u.sel(a)} x ${u.sel(b)}`, message: `regions overlap by ${Math.round(w)}x${Math.round(h)}px` });
        }
      }
    }
    return out;
  });
}

/** Internal links answer < 400; no download="true"; tel/mailto not stripped to a path. */
export async function probeLinks(page: Page, opts: { maxRequests?: number } = {}): Promise<Finding[]> {
  await inject(page);
  const links: { href: string; raw: string; download: string | null; sel: string }[] = await page.evaluate(() => {
    const u = (window as any).__uip;
    return (Array.from(document.querySelectorAll('a[href]')) as HTMLAnchorElement[]).map((a) => ({
      href: a.href,
      raw: a.getAttribute('href') || '',
      download: a.getAttribute('download'),
      sel: u.sel(a),
    }));
  });
  const out: Finding[] = [];
  const origin = new URL(page.url()).origin;
  const seen = new Set<string>();
  for (const l of links) {
    if (l.download !== null && ['true', 'false'].includes(l.download.trim().toLowerCase())) {
      out.push({ probe: 'links', severity: 'error', selector: l.sel, message: `download="${l.download}" becomes the file name` });
    }
    const raw = l.raw.trim();
    if (!/^[a-z][a-z0-9+.-]*:/i.test(raw)) {
      const bare = raw.replace(/^\//, '');
      if (/^\+?[\d\s()\-]{7,}$/.test(bare)) {
        out.push({ probe: 'links', severity: 'error', selector: l.sel, message: `phone without tel: scheme ("${raw}")` });
      } else if (/^[^/\s]+@[^/\s]+\.[a-z]{2,}$/i.test(bare)) {
        out.push({ probe: 'links', severity: 'error', selector: l.sel, message: `e-mail without mailto: scheme ("${raw}")` });
      }
    }
    let url: URL;
    try {
      url = new URL(l.href);
    } catch {
      out.push({ probe: 'links', severity: 'error', selector: l.sel, message: `invalid href "${l.raw}"` });
      continue;
    }
    if (url.origin !== origin || raw.startsWith('#')) continue;
    url.hash = '';
    const key = url.toString();
    if (seen.has(key) || seen.size >= (opts.maxRequests ?? 50)) continue;
    seen.add(key);
    const res = await page.request.get(key, { failOnStatusCode: false, maxRedirects: 5 });
    if (res.status() >= 400) {
      out.push({ probe: 'links', severity: 'error', selector: l.sel, message: `GET ${url.pathname} -> ${res.status()}` });
    }
  }
  return out;
}

/** Keyboard focus: every stop shows exactly one ring (outline XOR box-shadow ring, no parent ring on top). */
export async function probeFocus(page: Page, opts: { maxStops?: number } = {}): Promise<Finding[]> {
  await inject(page);
  const out: Finding[] = [];
  await page.evaluate(() => (document.activeElement as HTMLElement | null)?.blur());
  const seen = new Set<string>();
  for (let i = 0; i < (opts.maxStops ?? 30); i++) {
    await page.keyboard.press('Tab');
    const r = await page.evaluate(() => {
      const u = (window as any).__uip;
      const el = document.activeElement as HTMLElement | null;
      if (!el || el === document.body) return null;
      const ring = (s: CSSStyleDeclaration) => s.boxShadow && s.boxShadow !== 'none';
      const cs = getComputedStyle(el);
      const outline = cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0;
      const shadow = ring(cs);
      let parentRing = '';
      let p = el.parentElement;
      for (let k = 0; p && k < 3; k++, p = p.parentElement) {
        if (p.matches(':focus-within')) {
          const ps = getComputedStyle(p);
          if (ring(ps) || (ps.outlineStyle !== 'none' && parseFloat(ps.outlineWidth) > 0)) {
            parentRing = u.sel(p);
            break;
          }
        }
      }
      return { sel: u.sel(el), outline, shadow, parentRing };
    });
    if (!r) break;
    if (seen.has(r.sel)) break; // focus cycled
    seen.add(r.sel);
    if (!r.outline && !r.shadow && !r.parentRing) {
      out.push({ probe: 'focus', severity: 'error', selector: r.sel, message: 'no visible focus indicator' });
    } else if (r.outline && r.shadow) {
      out.push({ probe: 'focus', severity: 'error', selector: r.sel, message: 'double focus ring (outline + box-shadow ring)' });
    } else if (r.parentRing && (r.outline || r.shadow)) {
      out.push({ probe: 'focus', severity: 'error', selector: r.sel, message: `composite double ring: parent ${r.parentRing} paints :focus-within ring too` });
    }
  }
  return out;
}

/** Buttons laid out in one row share the same height (UX-CR-02). */
export async function probeRowHeights(page: Page): Promise<Finding[]> {
  await inject(page);
  return page.evaluate(() => {
    const u = (window as any).__uip;
    const out: any[] = [];
    const ctl = 'button, a[role="button"], input[type="submit"], input[type="button"], [data-ui*="btn"]';
    const parents = new Set<Element>();
    document.querySelectorAll(ctl).forEach((b) => b.parentElement && parents.add(b.parentElement));
    for (const p of parents) {
      const kids = (Array.from(p.children) as HTMLElement[]).filter((k) => k.matches(ctl) && u.visible(k));
      if (kids.length < 2) continue;
      // Same row = vertical ranges overlap (robust to different heights).
      const rows: HTMLElement[][] = [];
      for (const k of kids) {
        const r = k.getBoundingClientRect();
        const row = rows.find((g) => g.some((o) => {
          const q = o.getBoundingClientRect();
          return Math.min(q.bottom, r.bottom) - Math.max(q.top, r.top) > 0;
        }));
        if (row) row.push(k); else rows.push([k]);
      }
      for (const row of rows) {
        if (row.length < 2) continue;
        const hs = row.map((k) => Math.round(k.getBoundingClientRect().height));
        if (Math.max(...hs) - Math.min(...hs) > 1) {
          out.push({ probe: 'row-heights', severity: 'error', selector: u.sel(p), message: `controls in one row have different heights: ${hs.join('/')}px` });
        }
      }
    }
    return out;
  });
}

/** Icon + label CTAs stay on one line, icon beside (not above) the label (UX-CR-08). */
export async function probeCtaLine(page: Page): Promise<Finding[]> {
  await inject(page);
  return page.evaluate(() => {
    const u = (window as any).__uip;
    const out: any[] = [];
    const ctas = Array.from(document.querySelectorAll('button, a')) as HTMLElement[];
    for (const c of ctas) {
      if (!u.visible(c)) continue;
      const icon = c.querySelector('svg, img');
      const textNodes: Text[] = [];
      const walker = document.createTreeWalker(c, NodeFilter.SHOW_TEXT);
      for (let n = walker.nextNode(); n; n = walker.nextNode()) if ((n.textContent || '').trim()) textNodes.push(n as Text);
      if (!icon || !textNodes.length) continue;
      const tops = new Set<number>();
      let textTop = Infinity;
      for (const t of textNodes) {
        const range = document.createRange();
        range.selectNodeContents(t);
        for (const rr of Array.from(range.getClientRects())) {
          if (rr.width < 1) continue;
          tops.add(Math.round(rr.top / 4));
          textTop = Math.min(textTop, rr.top);
        }
      }
      const ir = icon.getBoundingClientRect();
      if (tops.size > 1) {
        out.push({ probe: 'cta-line', severity: 'error', selector: u.sel(c), message: 'CTA label wraps to several lines' });
      } else if (ir.height > 0 && ir.bottom <= textTop + 1) {
        out.push({ probe: 'cta-line', severity: 'error', selector: u.sel(c), message: 'CTA icon sits above the label' });
      }
    }
    return out;
  });
}

/** Tables are shown in full: fit, or the wrapper scrolls (no chewed trailing columns). */
export async function probeTables(page: Page): Promise<Finding[]> {
  await inject(page);
  return page.evaluate(() => {
    const u = (window as any).__uip;
    const out: any[] = [];
    for (const t of Array.from(document.querySelectorAll('table')) as HTMLElement[]) {
      if (!u.visible(t)) continue;
      const tr = t.getBoundingClientRect();
      for (let p = t.parentElement; p && p !== document.body; p = p.parentElement) {
        const cs = getComputedStyle(p);
        if (['auto', 'scroll'].includes(cs.overflowX)) break;
        if (['hidden', 'clip'].includes(cs.overflowX)) {
          const pr = p.getBoundingClientRect();
          if (tr.right > pr.right + 1 || tr.left < pr.left - 1) {
            out.push({ probe: 'tables', severity: 'error', selector: u.sel(t), message: `table chewed by ${u.sel(p)} (no horizontal scroll)` });
          }
          break;
        }
      }
    }
    return out;
  });
}

export async function runProbes(page: Page, names: ProbeName[] = ALL_PROBES): Promise<Finding[]> {
  const map: Record<ProbeName, (p: Page) => Promise<Finding[]>> = {
    headings: probeHeadings,
    overflow: probeOverflow,
    'page-scroll': probePageScroll,
    overlap: probeOverlap,
    links: probeLinks,
    focus: probeFocus,
    'row-heights': probeRowHeights,
    'cta-line': probeCtaLine,
    tables: probeTables,
  };
  const out: Finding[] = [];
  for (const n of names) out.push(...(await map[n](page)));
  return out;
}
