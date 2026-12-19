import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';

// The Data Dividend page (/data-recap) and its interest list (POST /api/data-recap) through the real app on a real
// SQLite database with every migration applied.

interface SqlStmt { get(...a: unknown[]): unknown; all(...a: unknown[]): unknown[]; run(...a: unknown[]): { changes: number | bigint; lastInsertRowid: number | bigint } }
interface SqlDb { prepare(sql: string): SqlStmt; exec(sql: string): void }
const nodeP = (globalThis as unknown as { process: { getBuiltinModule(id: string): unknown; cwd(): string } }).process;
const { DatabaseSync } = nodeP.getBuiltinModule('node:sqlite') as { DatabaseSync: new (path: string) => SqlDb };
const nfs = nodeP.getBuiltinModule('node:fs') as { readdirSync(p: string): string[]; readFileSync(p: string, enc: string): string };
function d1(db: SqlDb) {
  const prepare = (sql: string) => {
    let args: unknown[] = [];
    const norm = () => args.map((a) => (a === undefined ? null : typeof a === 'boolean' ? Number(a) : a)) as (string | number | null)[];
    const st = {
      sql,
      bind: (...a: unknown[]) => { args = a; return st; },
      first: async <T>() => (db.prepare(sql).get(...norm()) as T | undefined) ?? null,
      all: async <T>() => ({ results: db.prepare(sql).all(...norm()) as T[] }),
      run: async () => { const r = db.prepare(sql).run(...norm()); return { meta: { changes: Number(r.changes), last_row_id: Number(r.lastInsertRowid) } }; },
    };
    return st;
  };
  return { prepare, batch: async (stmts: { sql: string; run: () => Promise<unknown>; all: () => Promise<unknown> }[]) => { const out = []; for (const s of stmts) out.push(/^\s*select|\breturning\b/i.test(s.sql) ? await s.all() : await s.run()); return out; } };
}
function freshDb() {
  const db = new DatabaseSync(':memory:');
  const dir = `${nodeP.cwd()}/migrations`;
  for (const f of nfs.readdirSync(dir).filter((x) => x.endsWith('.sql')).sort()) db.exec(nfs.readFileSync(`${dir}/${f}`, 'utf8'));
  return db;
}

const ORIGIN = 'https://apply.test';
let sdb: SqlDb;
let extraEnv: Record<string, string> = {};
const pend: Promise<unknown>[] = [];
const exCtx = { waitUntil: (p: Promise<unknown>) => { pend.push(p.catch(() => null)); }, passThroughOnException: () => {} };
const settle = async () => { while (pend.length) await Promise.all(pend.splice(0)); };
const PAGE = '<!doctype html><html><head><title>t</title></head><body></body></html>';
const envFor = () => ({ DB: d1(sdb), SESSION_SECRET: 's'.repeat(32), ADMIN_PASSWORD: 'devpass', ASSETS: { fetch: async () => new Response(PAGE, { headers: { 'content-type': 'text/html; charset=utf-8' } }) }, ...extraEnv });
type App = { fetch: (r: Request, e: unknown, c: unknown) => Promise<Response> };
let app: App;

/** A browser: keeps its cookies between requests. */
function browser(ip = '203.0.113.7') {
  const jar = new Map<string, string>();
  const call = async (path: string, init: RequestInit = {}) => {
    const headers = new Headers(init.headers);
    headers.set('cf-connecting-ip', ip);
    if (!headers.has('accept-language')) headers.set('accept-language', 'en-AU,en;q=0.9');
    if (!headers.has('user-agent')) headers.set('user-agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36');
    if (jar.size) headers.set('cookie', [...jar].map(([k, v]) => `${k}=${v}`).join('; '));
    const res = await app.fetch(new Request(`${ORIGIN}${path}`, { ...init, headers }), envFor(), exCtx);
    for (const c of res.headers.getSetCookie?.() ?? []) { const [kv] = c.split(';'); const i = kv.indexOf('='); jar.set(kv.slice(0, i), kv.slice(i + 1)); }
    return res;
  };
  const post = async (path: string, body: Record<string, unknown>) => {
    const res = await call(path, { method: 'POST', headers: { origin: ORIGIN, 'sec-fetch-site': 'same-origin', 'content-type': 'application/json' }, body: JSON.stringify(body) });
    return { status: res.status, body: (await res.json()) as Record<string, unknown> };
  };
  return { call, post, jar };
}

const q = (sql: string, ...a: unknown[]) => sdb.prepare(sql).all(...(a as (string | number | null)[])) as Record<string, unknown>[];

beforeAll(async () => {
  vi.stubGlobal('HTMLRewriter', class { on() { return this; } transform(r: Response) { return r; } });
  vi.stubGlobal('fetch', vi.fn(async () => new Response('{"error":"offline"}', { status: 503, headers: { 'content-type': 'application/json' } })));
  app = (await import('../src/index')).default as unknown as App;
}, 60_000);
beforeEach(async () => {
  sdb = freshDb();
  extraEnv = {};
  pend.length = 0;
  (await import('../src/settings')).resetSettingsCache();
  (await import('../src/lib/hq-cache')).memoryClear();
});

describe('data-recap: page and interest list', () => {
  it('confirmation email passes the copy rules', async () => {
    const { auditEmail } = await import('../src/content/copy-rules');
    const { confirmationEmail } = await import('../src/data-recap/signup');
    const m = confirmationEmail('Dana', 'https://apply.test/data-recap');
    expect(auditEmail({ subject: m.subject, preheader: m.preheader, body: m.paras })).toEqual([]);
  });

  it('serves the page', async () => {
    expect((await browser().call('/data-recap')).status).toBe(200);
  });

  it('creates a tagged lead, tracks it, and links only the browser that created it', async () => {
    const b = browser();
    await b.call('/data-recap');
    const r = await b.post('/api/data-recap', { first_name: 'Dana', email: 'Dana@Example.com' });
    await settle();
    expect(r).toEqual({ status: 200, body: { ok: true } });
    const leads = q('SELECT id, first_name, email, phone FROM leads');
    expect(leads).toHaveLength(1);
    expect(leads[0]).toMatchObject({ first_name: 'Dana', email: 'dana@example.com', phone: null });
    expect(q("SELECT tag, source FROM lead_tags WHERE lead_id = ?", leads[0].id)).toEqual([{ tag: 'data-recap:interest', source: 'data-recap' }]);
    expect(q("SELECT lead_id FROM events WHERE name = 'data_recap_signup'")).toEqual([{ lead_id: leads[0].id }]);
    // One confirmation email (simulated without an email key), never a second for the same lead.
    expect(q("SELECT template, to_email, status FROM emails WHERE sequence = 'data-recap'")).toEqual([{ template: 'data_recap_confirm', to_email: 'dana@example.com', status: 'simulated' }]);
    await b.post('/api/data-recap', { first_name: 'Dana', email: 'dana@example.com' });
    await settle();
    expect(q("SELECT COUNT(*) AS n FROM emails WHERE sequence = 'data-recap'")).toEqual([{ n: 1 }]);

    // Someone else typing the same address: no second lead, no change to the first, no duplicate tag.
    const other = browser('198.51.100.9');
    expect((await other.post('/api/data-recap', { first_name: 'Mallory', email: 'dana@example.com' })).status).toBe(200);
    expect(q('SELECT first_name FROM leads')).toEqual([{ first_name: 'Dana' }]);
    expect(q('SELECT COUNT(*) AS n FROM lead_tags')).toEqual([{ n: 1 }]);
  });

  it('asks for a first name and a real email', async () => {
    const b = browser();
    expect(await b.post('/api/data-recap', { first_name: '', email: 'a@example.com' })).toMatchObject({ status: 400, body: { field: 'first_name' } });
    expect(await b.post('/api/data-recap', { first_name: 'Dana', email: 'nope' })).toMatchObject({ status: 400, body: { field: 'email' } });
    expect(q('SELECT COUNT(*) AS n FROM leads')).toEqual([{ n: 0 }]);
  });

  it('limits sign-ups per IP', async () => {
    const b = browser('192.0.2.44');
    for (let i = 0; i < 8; i++) expect((await b.post('/api/data-recap', { first_name: 'Dana', email: `d${i}@example.com` })).status).toBe(200);
    expect((await b.post('/api/data-recap', { first_name: 'Dana', email: 'd9@example.com' })).status).toBe(429);
  });
});
