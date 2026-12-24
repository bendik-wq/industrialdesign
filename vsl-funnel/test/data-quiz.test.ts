import { beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';

// The Data Value Score quiz (/data-quiz, POST /api/data-quiz) through the real app on a real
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

const ALL = { industry: 'health', sites: '4_10', years: '10', volume: '25_100k', structure: 'one', rights: 'unsure', goal: 'buy' };

describe('data-quiz: scoring', () => {
  it('scores, tiers and picks the two weakest factors', async () => {
    const { scoreDataQuiz } = await import('../src/data-recap/quiz');
    const r = scoreDataQuiz(ALL);
    expect(r.score).toBe(20 + 12 + 15 + 15 + 11 + 5);
    expect(r.tier.id).toBe('hidden');
    expect(r.gaps.map((g) => g.id)).toEqual(['rights', 'structure']);
    expect(r.multiSite).toBe(true);
    const top = scoreDataQuiz({ industry: 'health', sites: '11', years: '10', volume: '100k', structure: 'unified', rights: 'yes', goal: 'cash' });
    expect(top).toMatchObject({ score: 100, tier: { id: 'goldmine' }, gaps: [] });
    expect(scoreDataQuiz({ industry: 'other', sites: '1', years: 'lt2', volume: 'lt5k', structure: 'paper', rights: 'no', goal: 'debt' }).tier.id).toBe('early');
  });

  it('the page asks exactly the questions the server scores', async () => {
    const { QUESTIONS } = await import('../src/data-recap/quiz');
    const html = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
    const data = JSON.parse(html.split('<script type="application/json" id="qz-data">')[1].split('</script>')[0]) as { id: string; o: [string, string][] }[];
    expect(data.map((q) => q.id)).toEqual(QUESTIONS.map((q) => q.id));
    for (const q of QUESTIONS) expect(data.find((d) => d.id === q.id)!.o.map(([id]) => id)).toEqual(q.options.map((o) => o.id));
    const pts = JSON.parse(html.split('<script type="application/json" id="qz-pts">')[1].split('</script>')[0]) as Record<string, Record<string, number>>;
    expect(pts).toEqual(Object.fromEntries(QUESTIONS.map((q) => [q.id, Object.fromEntries(q.options.map((o) => [o.id, o.pts]))])));
  });

  it('opens with a recorded video message that says it is not a live call', () => {
    const html = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
    expect(html).toContain('id="answer"');
    expect(html).toContain('/media/data-call/reel.mp4');
    // Straight from /assets the server ignores Range requests, and iPhones then refuse to play the video.
    expect(html).not.toMatch(/\/assets\/[^"']+\.mp4/);
    expect(html).toContain('Recorded video, not a live call.');
    expect(html).toContain('playsinline');
    // The animated preview and the one screen readers get are the same words, and neither gives the point away.
    const say = (JSON.parse(html.match(/const SAY = (\[.*\]), HID = /)![1]) as [string, number][][]).map((l) => l.map(([w]) => w).join(' '));
    const spoken = html.match(/Preview of the video: “(.*?)”/)![1].replace(/[.,…]/g, '');
    expect(spoken).toBe(say.join(' ').replace(/[.,…]/g, ''));
    expect(spoken).not.toContain('structure of the money');
  });

  it('only sends events the funnel records', async () => {
    const { CLIENT_EVENTS } = await import('../src/tracking/catalog');
    const html = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
    const sent = [...new Set([...html.matchAll(/track\('([a-z_]+)'/g)].map((m) => m[1]))].sort();
    expect(sent).toEqual(['data_call_answer', 'data_call_complete', 'data_call_exit', 'data_call_ring', 'data_quiz_answer', 'data_quiz_result', 'data_quiz_start']);
    expect(sent.filter((n) => !CLIENT_EVENTS.has(n))).toEqual([]);
  });

  it('score email passes the copy rules', async () => {
    const { auditEmail } = await import('../src/content/copy-rules');
    const { scoreDataQuiz, scoreEmail } = await import('../src/data-recap/quiz');
    const m = scoreEmail('Dana', scoreDataQuiz(ALL), 'https://apply.test/data-recap');
    expect(auditEmail({ subject: m.subject, preheader: m.preheader, body: m.paras })).toEqual([]);
  });
});

describe('data-quiz: videos', () => {
  it('answers partial requests, which iPhones need to play video', async () => {
    const bytes = Uint8Array.from({ length: 1000 }, (_, k) => k % 251);
    (extraEnv as Record<string, unknown>).ASSETS = { fetch: async (r: Request) => (new URL(r.url).pathname === '/assets/data-call/reel.mp4' ? new Response(bytes, { headers: { 'content-type': 'video/mp4' } }) : new Response('missing', { status: 404 })) };
    const get = (range?: string, file = 'reel.mp4') => browser().call(`/media/data-call/${file}`, range ? { headers: { range } } : {});
    const probe = await get('bytes=0-1'); // the first thing Safari asks
    expect([probe.status, probe.headers.get('content-range'), probe.headers.get('content-length'), probe.headers.get('content-type')]).toEqual([206, 'bytes 0-1/1000', '2', 'video/mp4']);
    const middle = await get('bytes=400-499');
    expect(middle.status).toBe(206);
    expect(new Uint8Array(await middle.arrayBuffer())).toEqual(bytes.slice(400, 500));
    expect((await get('bytes=990-')).headers.get('content-range')).toBe('bytes 990-999/1000');
    expect((await get('bytes=2000-')).status).toBe(416);
    const whole = await get();
    expect([whole.status, whole.headers.get('accept-ranges'), (await whole.arrayBuffer()).byteLength]).toEqual([200, 'bytes', 1000]);
    expect((await get(undefined, 'other.mp4')).status).toBe(404);
  });
});

describe('data-quiz: gate', () => {
  it('serves the page', async () => {
    expect((await browser().call('/data-quiz')).status).toBe(200);
  });

  it('stores what people do on the call, in the shape the page sends it', async () => {
    const b = browser();
    await b.call('/data-quiz');
    const beacon = (n: string, p: Record<string, unknown>) => b.call('/api/e', { method: 'POST', headers: { origin: ORIGIN, 'sec-fetch-site': 'same-origin', 'content-type': 'text/plain' }, body: JSON.stringify({ path: '/data-quiz', url: `${ORIGIN}/data-quiz`, events: [{ n, p }] }) });
    await beacon('data_call_ring', {});
    await beacon('data_call_answer', {});
    await beacon('data_call_exit', { how: 'cta_end', watched: 71 });
    await beacon('not_on_the_list', {});
    await settle();
    const rows = q("SELECT name, path, props FROM events WHERE name LIKE 'data_call_%' OR name = 'not_on_the_list' ORDER BY rowid");
    expect(rows.map((r) => [r.name, r.path])).toEqual([['data_call_ring', '/data-quiz'], ['data_call_answer', '/data-quiz'], ['data_call_exit', '/data-quiz']]);
    expect(JSON.parse(String(rows[2].props))).toMatchObject({ how: 'cta_end', watched: 71 });
  });

  it('returns the score, tags the lead, adds it to the training list and emails once', async () => {
    const b = browser();
    const r = await b.post('/api/data-quiz', { first_name: 'Dana', email: 'dana@example.com', answers: ALL });
    await settle();
    expect(r.status).toBe(200);
    expect(r.body).toMatchObject({ ok: true, score: 78, tier: { id: 'hidden' } });
    const lead = q('SELECT id FROM leads')[0];
    expect(q('SELECT tag FROM lead_tags WHERE lead_id = ? ORDER BY tag', lead.id).map((t) => t.tag)).toEqual(
      ['data-quiz:goal:buy', 'data-quiz:hidden', 'data-quiz:industry:health', 'data-quiz:sites:4_10', 'data-recap:interest']);
    expect(q("SELECT template FROM emails WHERE sequence = 'data-quiz'")).toEqual([{ template: 'data_quiz_score' }]);
    expect(q("SELECT COUNT(*) AS n FROM events WHERE name = 'data_quiz_lead'")).toEqual([{ n: 1 }]);
    // Retaking it: tags replaced, no second email the same day.
    await b.post('/api/data-quiz', { first_name: 'Dana', email: 'dana@example.com', answers: { ...ALL, rights: 'yes', goal: 'cash' } });
    await settle();
    expect(q("SELECT tag FROM lead_tags WHERE lead_id = ? AND tag LIKE 'data-quiz:goal:%'", lead.id)).toEqual([{ tag: 'data-quiz:goal:cash' }]);
    expect(q("SELECT COUNT(*) AS n FROM emails WHERE sequence = 'data-quiz'")).toEqual([{ n: 1 }]);
  });

  it('needs every answer, a name and a real email', async () => {
    const b = browser();
    expect(await b.post('/api/data-quiz', { first_name: 'Dana', email: 'dana@example.com', answers: { ...ALL, rights: 'bogus' } })).toMatchObject({ status: 400, body: { field: 'answers' } });
    expect(await b.post('/api/data-quiz', { first_name: '', email: 'dana@example.com', answers: ALL })).toMatchObject({ status: 400, body: { field: 'first_name' } });
    expect(await b.post('/api/data-quiz', { first_name: 'Dana', email: 'x', answers: ALL })).toMatchObject({ status: 400, body: { field: 'email' } });
    expect(q('SELECT COUNT(*) AS n FROM leads')).toEqual([{ n: 0 }]);
  });

  it('limits tries per IP', async () => {
    const b = browser('192.0.2.77');
    for (let k = 0; k < 8; k++) expect((await b.post('/api/data-quiz', { first_name: 'Dana', email: `d${k}@example.com`, answers: ALL })).status).toBe(200);
    expect((await b.post('/api/data-quiz', { first_name: 'Dana', email: 'd9@example.com', answers: ALL })).status).toBe(429);
  });
});
