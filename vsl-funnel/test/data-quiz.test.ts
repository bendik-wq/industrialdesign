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

  it('opens with a video message and its length, and leaves his point for the video', () => {
    const html = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
    expect(html).toContain('id="answer"');
    expect(html).toContain('/media/data-call/reel.mp4');
    // Straight from /assets the server ignores Range requests, and iPhones then refuse to play the video.
    expect(html).not.toMatch(/\/assets\/[^"']+\.mp4/);
    expect(html).toContain('<span>Incoming video message</span><span id="dur"></span>');
    expect(html).not.toContain('not a live call'); // Bendik, 2026-12-24: no disclaimer line under the buttons
    expect(html).toContain('playsinline');
    // The animated preview and the one screen readers get are the same words, and neither gives the point away.
    const say = (JSON.parse(html.match(/const SAY = (\[.*\]), HID = /)![1]) as [string, number][][]).map((l) => l.map(([w]) => w).join(' '));
    const spoken = html.match(/Preview of the video: “(.*?)”/)![1].replace(/[.,…]/g, '');
    expect(spoken).toBe(say.join(' ').replace(/[.,…]/g, ''));
    expect(spoken).not.toContain('structure of the money');
    // "His next 5 words" and "21 seconds in" are counted and timed from the reel; the screen-reader text says the same second.
    const [, hidden, at] = html.match(/HID = '([^']+)', HID_AT = (\d+);/)!;
    expect(hidden.split(' ')).toHaveLength(5);
    expect(html).toContain(`He finishes the sentence ${at} seconds in.`);
  });

  it('only sends events the funnel records', async () => {
    const { CLIENT_EVENTS } = await import('../src/tracking/catalog');
    const html = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
    const sent = [...new Set([...html.matchAll(/track\('([a-z_]+)'/g)].map((m) => m[1]))].sort();
    expect(sent).toEqual(['data_call_answer', 'data_call_complete', 'data_call_exit', 'data_call_ring', 'data_quiz_answer', 'data_quiz_result', 'data_quiz_start']);
    expect(sent.filter((n) => !CLIENT_EVENTS.has(n))).toEqual([]);
  });

  it('score email passes the copy rules, counts the gaps it lists, never promises a price and ends where the page ends', async () => {
    const { auditEmail } = await import('../src/content/copy-rules');
    const { scoreDataQuiz, scoreEmail } = await import('../src/data-recap/quiz');
    const best = { ...ALL, sites: '11', years: '10', volume: '100k', structure: 'unified', rights: 'yes' };
    const early = { ...ALL, sites: '1', years: 'lt2', volume: 'lt5k', structure: 'paper', rights: 'no' };
    const untapped = { ...early, years: '10', volume: '25_100k' };
    for (const [answers, gaps] of [[{ ...best, sites: '1', volume: 'lt5k' }, 2], [{ ...best, sites: '1' }, 1], [best, 0], [untapped, 2], [early, 2]] as const) {
      const r = scoreDataQuiz(answers);
      expect(r.gaps).toHaveLength(gaps);
      const m = scoreEmail('Dana', r, ORIGIN);
      expect(auditEmail({ subject: m.subject, preheader: m.preheader, body: m.paras })).toEqual([]);
      const text = [m.preheader, ...m.paras].join('\n');
      expect(text.match(/two gaps to close first/g)?.length ?? 0).toBe(gaps === 2 ? 2 : 0);
      expect(text.match(/the gap to close first/gi)?.length ?? 0).toBe(gaps === 1 ? 2 : 0);
      expect(text).not.toMatch(/data could be worth/i);
      expect(m.button).toEqual({ label: "Talk to Josh's team", href: `${ORIGIN}/apply` }); // short, so the arrow stays on its line on a phone
    }
    // The last line is the result page's last loop, for the same tiers and in the same words.
    const page = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
    const last = (a: typeof ALL) => { const r = scoreDataQuiz(a); return [r.tier.id, scoreEmail('Dana', r, ORIGIN).paras.at(-1)]; };
    const much = 'That depends on your records, your consents and the buyer.', first = 'That depends on your area, your industry and who’s ready to sell.';
    expect(last(best)).toEqual(['goldmine', `A quiz can't tell you how much AI companies would pay. ${much}`]);
    expect(last(ALL)).toEqual(['hidden', `A quiz can't tell you how much AI companies would pay. ${much}`]);
    expect(last(untapped)).toEqual(['untapped', `A quiz can't tell you who to buy first. ${first}`]);
    expect(last(early)).toEqual(['early', `A quiz can't tell you who to buy first. ${first}`]);
    for (const words of [much, first, 'href="/apply"', "const price = r.tier.id === 'goldmine' || r.tier.id === 'hidden';"]) expect(page).toContain(words);
  });
});

describe('data-quiz: open loops', () => {
  type A = Record<string, string>;
  type Loops = { total(a: A): number; found(a: A): number; biggest(a: A): string[]; strongest(a: A): string; key(a: A): number; isGap(a: A, id: string): boolean };
  const html = nfs.readFileSync(`${nodeP.cwd()}/public/data-quiz.html`, 'utf8');
  const json = (id: string) => JSON.parse(html.split(`<script type="application/json" id="${id}">`)[1].split('</script>')[0]);
  const qs = json('qz-data') as { id: string; t: string; h: string; o: [string, string, string?][] }[];
  const pts = json('qz-pts') as Record<string, Record<string, number>>;
  // The page's own code, run here: it decides what the gate blurs.
  const loops = (new Function(`return ${html.split('const makeLoops = ')[1].split('\n  };\n')[0]}\n  }`)() as (p: unknown) => Loops)(pts);
  const payoff = (a: A, id: string) => qs.find((x) => x.id === id)!.o.find(([o]) => o === a[id])![2]!;
  const everyone = () => qs.reduce<A[]>((all, x) => all.flatMap((a) => x.o.map(([o]) => ({ ...a, [x.id]: o }))), [{}]);

  it('locks exactly what the server then shows, and closes every loop, for all 24,576 sets of answers', async () => {
    const { scoreDataQuiz } = await import('../src/data-recap/quiz');
    const titles = Object.fromEntries([...html.match(/const GAP = \{(.*?)\};/)![1].matchAll(/(\w+): '([^']+)'/g)].map((m) => [m[1], m[2]]));
    const wrong: string[] = [];
    const sets = everyone();
    for (const a of sets) {
      const r = scoreDataQuiz(a), ids = r.gaps.map((g) => g.id as string), fix = (id: string) => r.gaps.find((g) => g.id === id)?.fix ?? '';
      const check = (ok: boolean, what: string) => { if (!ok && wrong.length < 5) wrong.push(`${what}: ${JSON.stringify(a)}`); };
      check(loops.total(a) === r.score, 'locked score');
      check(loops.biggest(a).join() === ids.join() && r.gaps.every((g) => titles[g.id] === g.title), 'locked gaps');
      check(!loops.found(a) || loops.isGap(a, ids[0]), 'a gap called out during the quiz, but the biggest gap is another one');
      check(!/is a gap|a gap\./.test(payoff(a, loops.strongest(a))), 'the strongest point is a gap');
      // Answers that say the fix is in the result.
      if (a.sites === '1') check(!r.multiSite && html.includes('is to buy the competitors around you'), 'one site');
      if (a.years === 'lt2') check(fix('years').includes('An older competitor brings its whole history'), 'short history');
      if (a.structure === 'paper') check(fix('structure').includes('The first fix is'), 'paper');
      // "License your data" is never the key step when the result says their data isn't licensable yet.
      check([1, 2, 3].includes(loops.key(a)) && !(r.tier.id === 'early' && loops.key(a) === 1), 'key step');
    }
    expect(sets).toHaveLength(24576);
    expect(wrong).toEqual([]);
  });

  it('asks before it explains: a hook under every question, a payoff for every answer, clean copy', async () => {
    const { auditCopy } = await import('../src/content/copy-rules');
    const lines = qs.flatMap((x) => [x.h, ...(x.id === 'goal' ? [] : x.o.map((o) => o[2] ?? `missing payoff: ${x.id} ${o[0]}`))]);
    expect(lines.filter((l) => !l || l.startsWith('missing'))).toEqual([]);
    expect(lines.flatMap((l) => auditCopy(l).map((i) => `${i.rule}: ${l}`))).toEqual([]);
    expect(lines.filter((l) => l.length > 85)).toEqual([]); // two lines on a phone
    // An answer is called a gap exactly when the page counts it as one.
    for (const x of qs) for (const [id, , pay] of x.o) if (pay) expect([x.id, id, /is a gap|are a gap|a gap\./.test(pay)]).toEqual([x.id, id, loops.isGap({ [x.id]: id }, x.id)]);
    // "This one moves your score the most."
    const swing = Object.entries(pts).map(([id, o]) => [id, Math.max(...Object.values(o)) - Math.min(...Object.values(o))] as const).sort((x, y) => y[1] - x[1]);
    expect(swing[0][0]).toBe('volume');
    expect(swing[0][1]).toBeGreaterThan(swing[1][1]);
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

  it('the score email shows an unsubscribe link, and the link works', async () => {
    extraEnv = { RESEND_API_KEY: 're_test', EMAIL_FROM: 'Josh Li <josh@apply.test>', BUSINESS_ADDRESS: '1 Test Street, Sheridan, WY' };
    const offline = globalThis.fetch;
    const sent: { html: string; text: string; headers: Record<string, string> }[] = [];
    vi.stubGlobal('fetch', vi.fn(async (url: string, init: { body: string }) => {
      if (String(url) !== 'https://api.resend.com/emails') return offline(url, init as unknown as RequestInit);
      sent.push(JSON.parse(init.body));
      return Response.json({ id: 're_1' });
    }));
    const b = browser();
    try { await b.post('/api/data-quiz', { first_name: 'Dana', email: 'dana@example.com', answers: ALL }); await settle(); } finally { vi.stubGlobal('fetch', offline); }
    expect(sent).toHaveLength(1);
    const [mail] = sent;
    const link = mail.html.match(/<a href="([^"]+)"[^>]*>Unsubscribe<\/a>/)![1];
    expect(link).toMatch(/^https:\/\/apply\.test\/u\/[^/]+\/[0-9a-f]{20}$/);
    expect(mail.headers['List-Unsubscribe']).toBe(`<${link}>`);
    expect(mail.html).toContain('1 Test Street, Sheridan, WY<br><a href=');
    expect(mail.text).toContain(`1 Test Street, Sheridan, WY\nUnsubscribe: ${link}`);
    // Opening the link only asks (mail scanners open links too); pressing the button does it.
    const gone = () => q('SELECT unsubscribed_at IS NOT NULL AS gone FROM leads');
    expect(await (await b.call(new URL(link).pathname)).text()).toContain('Stop all emails to <strong>dana@example.com</strong>?');
    expect(gone()).toEqual([{ gone: 0 }]);
    expect((await b.call(new URL(link).pathname, { method: 'POST' })).status).toBe(200);
    expect(gone()).toEqual([{ gone: 1 }]);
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
