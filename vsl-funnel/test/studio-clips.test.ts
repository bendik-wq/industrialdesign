import { afterEach, beforeAll, beforeEach, describe, expect, it, vi } from 'vitest';
import type { Runtime } from '../src/app';
import { auditCopy } from '../src/content/copy-rules';
import { type SqlDb, d1, fakeAi, fakeEditor, fakeR2 } from './studio-fakes';
import { freshDb } from './studio-fakes';

// G&L Studio viral clips end to end on an in-memory D1: "Make viral clips" on a raw recording with automatic editing
// off → transcribed → moments picked (Claude faked, then the rules) → rendered in the (fake) editor → clips in R2 and
// in the API; one failing clip, a crashed render, the owner's hook edit, and the refusals. The real ffmpeg work of a
// clip was run in the editor image (Docker).

const ORIGIN = 'https://apply.test';
let sdb: SqlDb;
let r2: ReturnType<typeof fakeR2>;
let editor: ReturnType<typeof fakeEditor> | null;
let ai: ReturnType<typeof fakeAi> | null;
const pend: Promise<unknown>[] = [];
const exCtx = { waitUntil: (p: Promise<unknown>) => { pend.push(p.catch(() => null)); }, passThroughOnException: () => {} };
const settle = async () => { while (pend.length) await Promise.all(pend.splice(0)); };
const envFor = (o: { storage?: boolean } = {}) => ({
  DB: d1(sdb), SESSION_SECRET: 'studio-test-secret-'.padEnd(40, 'x'), ADMIN_PASSWORD: 'devpass-owner',
  ASSETS: { fetch: async () => new Response('<!doctype html><html><body>HQ</body></html>', { headers: { 'content-type': 'text/html' } }) },
  ...(o.storage === false ? {} : { STUDIO: r2 }),
  ...(editor ? { STUDIO_EDITOR: editor.ns } : {}),
  ...(ai ? { AI: ai } : {}),
});
type App = { fetch: (r: Request, e: unknown, c: unknown) => Promise<Response> };
let app: App;
let storage = true;
const call = (path: string, init: RequestInit = {}) => {
  const headers = new Headers(init.headers);
  headers.set('cf-connecting-ip', '198.51.100.9');
  return app.fetch(new Request(`${ORIGIN}${path}`, { ...init, headers }), envFor({ storage }), exCtx);
};
const same = { origin: ORIGIN, 'sec-fetch-site': 'same-origin' };
const json = { ...same, 'content-type': 'application/json' };
let owner = '';
async function login() {
  const res = await call('/admin/login', { method: 'POST', headers: { ...same, 'content-type': 'application/x-www-form-urlencoded' }, body: 'password=devpass-owner' });
  return (res.headers.getSetCookie?.() ?? []).map((c) => c.split(';')[0]).find((c) => c.startsWith('_fa=')) ?? '';
}
const api = (path: string, init: RequestInit & { cookie?: string } = {}) => call(`/admin/api/studio${path}`, { ...init, headers: { ...(init.method && init.method !== 'GET' ? json : same), cookie: init.cookie ?? owner, ...(init.headers as Record<string, string> | undefined) } });
const PART = 10 * 1024 * 1024;

beforeAll(async () => {
  vi.stubGlobal('HTMLRewriter', class { on() { return this; } transform(r: Response) { return r; } });
  vi.stubGlobal('fetch', vi.fn(async () => new Response('{"error":"offline"}', { status: 503 })));
  app = (await import('../src/index')).default as unknown as App;
}, 60_000);
beforeEach(async () => {
  sdb = freshDb();
  r2 = fakeR2();
  editor = null; ai = null; storage = true;
  pend.length = 0;
  (await import('../src/settings')).resetSettingsCache();
  (await import('../src/lib/hq-cache')).memoryClear();
  (await import('../src/studio/pipeline')).setStudioFetch(undefined);
  (await import('../src/studio/pipeline')).setStudioBrain(null);
  (await import('../src/studio/clips')).setViralBrain(null);
  owner = await login();
  expect(owner).not.toBe('');
});
afterEach(async () => { await settle(); });

async function record(o: { parts?: number[]; markers?: unknown[] } = {}) {
  const res = await api('/uploads', { method: 'POST', body: JSON.stringify({ title: 'Seller finance, explained', layout: 'orbit', mime: 'video/webm;codecs=vp9,opus', width: 3840, height: 2160 }) });
  expect(res.status).toBe(200);
  const { id, partSize } = (await res.json()) as { id: string; partSize: number };
  expect(partSize).toBe(PART);
  const sizes = o.parts ?? [PART, 1234];
  for (let i = 0; i < sizes.length; i++) {
    const r = await api(`/uploads/${id}/parts/${i + 1}`, { method: 'PUT', headers: { 'content-type': 'application/octet-stream' }, body: new Uint8Array(sizes[i]) });
    expect(r.status, `part ${i + 1}`).toBe(200);
  }
  return id;
}
const row = (id: string) => sdb.prepare('SELECT * FROM studio_videos WHERE id = ?').get(id) as Record<string, unknown>;
const events = (id: string) => (sdb.prepare('SELECT message FROM studio_events WHERE video_id = ? ORDER BY id').all(id) as { message: string }[]).map((e) => e.message);
async function rtFor(): Promise<Runtime> {
  const env = envFor() as unknown as Runtime['env'];
  const settings = await (await import('../src/settings')).loadSettings(env);
  return { env, settings, reps: [], origin: ORIGIN, waitUntil: (p) => { pend.push(p.catch(() => null)); } };
}
async function setSettings(kv: Record<string, string>) {
  for (const [k, v] of Object.entries(kv)) sdb.prepare('INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value').run(k, v, Date.now());
  (await import('../src/settings')).resetSettingsCache();
}


async function driveClips(id: string, max = 80) {
  const { advanceClips } = await import('../src/studio/clips');
  await settle();
  for (let i = 0; i < max; i++) {
    sdb.prepare('UPDATE studio_clip_runs SET next_at = NULL, lease_until = NULL WHERE video_id = ?').run(id);
    const r = await advanceClips(await rtFor(), id);
    await settle();
    if (r.done) return r;
  }
  throw new Error(`clips did not finish: ${JSON.stringify(sdb.prepare('SELECT * FROM studio_clip_runs WHERE video_id = ?').get(id))}`);
}
const run = (id: string) => sdb.prepare('SELECT * FROM studio_clip_runs WHERE video_id = ?').get(id) as Record<string, unknown>;
const clipRows = (id: string) => sdb.prepare('SELECT * FROM studio_clips WHERE video_id = ? ORDER BY n').all(id) as Record<string, unknown>[];
const BRAIN_PICKS = JSON.stringify({ clips: [
  { start_sentence: 4, end_sentence: 7, scores: { hook: 9, curiosity: 8, specificity: 6, payoff: 8, clarity: 9 }, reason: 'Opens cold and lands the point.', hook: { text: 'This is the deal' } },
  { start_sentence: 0, end_sentence: 3, scores: { hook: 7, curiosity: 7, specificity: 5, payoff: 6, clarity: 8 }, reason: 'A clean greeting into the deal.', hook: { text: 'Book a free call: the deal' } },
  { start_sentence: 8, end_sentence: 11, scores: { hook: 6, curiosity: 6, specificity: 5, payoff: 6, clarity: 7 }, reason: 'Repeats it.', hook: { text: 'Hello there, this is the deal' } },
] });

async function rawRecording() {
  await setSettings({ STUDIO_AUTO_EDIT: 'off' });
  const id = await record();
  await api(`/uploads/${id}/complete`, { method: 'POST', body: JSON.stringify({ duration_s: 180 }) });
  await settle();
  expect(row(id).status).toBe('skipped');
  return id;
}

describe('viral clips', () => {
  it('with automatic editing off: transcribe, pick with Claude, render 3 clips, serve them; the video stays a raw file', async () => {
    editor = fakeEditor(r2, { chunks: 6, probe: { duration: 180 } });
    ai = fakeAi();
    let ask = { system: '', user: '' };
    (await import('../src/studio/clips')).setViralBrain(async (_rt, a) => { ask = a; return BRAIN_PICKS; });
    const id = await rawRecording();
    const before = await (await api(`/videos/${id}/clips`)).json() as Record<string, unknown>;
    expect(before).toMatchObject({ ok: true, run: null, clips: [], canMake: true, reason: null });
    const res = await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' });
    expect(res.status).toBe(200);
    expect(await res.json()).toMatchObject({ ok: true, status: 'transcribing', run: { status: 'transcribing', active: true } });
    // a second press while it works is refused
    expect((await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' })).status).toBe(409);
    const r = await driveClips(id);
    expect(r.status).toBe('done');
    expect(row(id).status).toBe('skipped'); // the video itself is untouched
    expect(row(id).transcript_key).toBe(`transcripts/${id}.json`);
    expect(run(id)).toMatchObject({ status: 'done', progress: 1, brain: 'claude', detail: '3 clips ready', error: null });
    expect(ask.system).toContain('never call a call');
    expect(ask.user).toMatch(/^\[0\] 1\.0-2\.0 Hello there\./m);
    const clips = clipRows(id);
    expect(clips.map((c) => c.status)).toEqual(['ready', 'ready', 'ready']);
    expect(clips[0]).toMatchObject({ n: 1, hook: 'This is the deal', score: 81, r2_key: `clips/${id}-1.mp4`, cover_key: `clips/${id}-1.jpg`, version: 1, reason: 'Opens cold and lands the point.' });
    // Claude's "free call" hook broke the house rules: replaced by a quote from the clip
    expect(String(clips[1].hook)).not.toMatch(/free/i);
    expect(String(run(id).issues)).toMatch(/clip 2: hook replaced with a quote/);
    for (const c of clips) { expect(Number(c.end_s) - Number(c.start_s)).toBeGreaterThanOrEqual(20); expect(Number(c.end_s) - Number(c.start_s)).toBeLessThanOrEqual(60); }
    // What the container got: one clips job, signed links, the clip's own -ss/-t before -i
    const job = editor.seen.filter((s) => s.path === '/jobs').map((s) => s.body!).find((b) => b.kind === 'clips')!;
    expect(String(job.rawUrl)).toMatch(new RegExp(`^${ORIGIN}/studio/blob/${id}/raw\\?e=\\d+&s=[0-9a-f]{40}$`));
    const jc = job.clips as { n: number; args: string[]; uploadUrl: string; coverUrl: string; files: Record<string, string> }[];
    expect(jc.map((c) => c.n)).toEqual([1, 2, 3]);
    expect(jc[0].args.slice(0, 6)).toEqual(['-ss', String(clips[0].start_s), '-t', expect.any(String), '-i', '{src}']);
    expect(jc[0].uploadUrl).toMatch(new RegExp(`/studio/blob/${id}/clip-1\\?e=`));
    expect(jc[0].coverUrl).toMatch(new RegExp(`/studio/blob/${id}/cover-1\\?e=`));
    expect(Object.keys(jc[0].files).sort()).toEqual(['clip-1.ass', 'clip-1.txt']); // no music library: no music
    expect(jc[0]).not.toHaveProperty('music');
    // The API: list summary, the clips, the video and the download
    const list = await (await api('/videos')).json() as { videos: { id: string; clips: unknown }[] };
    expect(list.videos.find((v) => v.id === id)!.clips).toMatchObject({ status: 'done', ready: 3, total: 3 });
    const d = await (await api(`/videos/${id}/clips`)).json() as { clips: { url: string; download_url: string; cover_url: string; scores: unknown }[] };
    expect(d.clips[0]).toMatchObject({ url: `/admin/api/studio/videos/${id}/clips/1/video?v=1`, cover_url: `/admin/api/studio/videos/${id}/clips/1/cover?v=1`, scores: { hook: 9, curiosity: 8, specificity: 6, payoff: 8, clarity: 9 } });
    const vid = await api(`/videos/${id}/clips/1/video`, { headers: { range: 'bytes=0-99' } });
    expect(vid.status).toBe(206);
    expect(vid.headers.get('content-type')).toBe('video/mp4');
    const dl = await api(d.clips[0].download_url.replace('/admin/api/studio', ''));
    expect(dl.headers.get('content-disposition')).toMatch(/attachment; filename="Seller finance explained - clip 1\.mp4"/);
    expect((await api(`/videos/${id}/clips/1/cover`)).headers.get('content-type')).toBe('image/jpeg');
    // Events read as plain sentences
    const msgs = events(id);
    expect(msgs).toEqual(expect.arrayContaining(['Making viral clips: transcribing first', 'Rendering 3 clips at 1080x1920']));
    expect(msgs.find((m) => m.startsWith('Picked '))).toMatch(/^Picked 3 moments \(Claude\): 81\/100, \d+\/100, \d+\/100$/);
    for (const m of msgs) expect(auditCopy(m), m).toEqual([]);
  });

  it('the owner edits a hook: only that clip renders again; a "free call" hook is refused', async () => {
    editor = fakeEditor(r2, { chunks: 6, probe: { duration: 180 } });
    ai = fakeAi();
    (await import('../src/studio/clips')).setViralBrain(async () => BRAIN_PICKS);
    const id = await rawRecording();
    await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' });
    await driveClips(id);
    const bad = await api(`/videos/${id}/clips/2`, { method: 'PATCH', body: JSON.stringify({ hook: 'Grab a free strategy call' }) });
    expect(bad.status).toBe(400);
    expect(((await bad.json()) as { error: string }).error).toMatch(/never called "free"/);
    const ok = await api(`/videos/${id}/clips/2`, { method: 'PATCH', body: JSON.stringify({ hook: 'Say hello to the *deal*' }) });
    expect(ok.status).toBe(200);
    expect(run(id)).toMatchObject({ status: 'rendering' });
    await driveClips(id);
    const clips = clipRows(id);
    expect(clips.map((c) => [c.n, c.version, c.status])).toEqual([[1, 1, 'ready'], [2, 2, 'ready'], [3, 1, 'ready']]);
    expect(clips[1].hook).toBe('Say hello to the deal'); // the old *accent* stars are dropped: plain white type
    const jobs = editor.seen.filter((s) => s.path === '/jobs' && s.body!.kind === 'clips').map((s) => (s.body!.clips as { n: number; files: Record<string, string> }[]));
    expect(jobs.map((j) => j.map((c) => c.n))).toEqual([[1, 2, 3], [2]]);
    expect(jobs[1][0].files['clip-2.ass']).toMatch(/,Hook,,0,0,0,,\{[^}]*\}Say hello to the deal$/m);
    expect(jobs[1][0].files['clip-2.ass']).not.toMatch(/\\c&H|\*/);
  });

  it('one clip fails: the others are ready and the failed one says why; a crashed render retries, then stops with a plain error', async () => {
    editor = fakeEditor(r2, { chunks: 6, probe: { duration: 180 }, failClips: [2] });
    ai = fakeAi();
    const id = await rawRecording(); // no Claude here: the rules scorer picks
    await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' });
    expect((await driveClips(id)).status).toBe('done');
    expect(run(id)).toMatchObject({ brain: 'rules' });
    const clips = clipRows(id);
    expect(clips.find((c) => c.n === 2)).toMatchObject({ status: 'failed', error: 'The render failed: ffmpeg exited 1: bad input' });
    expect(clips.filter((c) => c.status === 'ready').length).toBe(clips.length - 1);
    expect(String(run(id).detail)).toMatch(/clips? ready, 1 failed$/);

    editor = fakeEditor(r2, { chunks: 6, probe: { duration: 180 }, clipsCrash: 'ffmpeg stopped: it made no progress for 120 s' });
    const again = await (await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' })).json() as { status: string };
    expect(again.status).toBe('picking'); // new picks from the saved transcript: no transcribing
    expect((await driveClips(id)).status).toBe('failed');
    expect(run(id)).toMatchObject({ status: 'failed', failed_stage: 'rendering', error: 'The clips render failed: ffmpeg stopped: it made no progress for 120 s' });
    expect(clipRows(id).every((c) => c.status === 'failed')).toBe(true);
    const d = await (await api(`/videos/${id}/clips`)).json() as { run: { error: string } };
    expect(d.run.error).toMatch(/made no progress/);
    // Fixed: Try again renders the same picks.
    editor = fakeEditor(r2, { chunks: 6, probe: { duration: 180 } });
    expect(await (await api(`/videos/${id}/clips`, { method: 'POST', body: JSON.stringify({ mode: 'retry' }) })).json()).toMatchObject({ status: 'rendering' });
    expect((await driveClips(id)).status).toBe('done');
    expect(clipRows(id).every((c) => c.status === 'ready')).toBe(true);
  });

  it('music: a ready track goes to the editor as a signed link with a no-music fallback; the owner can turn it off', async () => {
    editor = fakeEditor(r2, { chunks: 6, probe: { duration: 180 } });
    ai = fakeAi();
    await setSettings({ ELEVENLABS_API_KEY: 'sk_test_music' });
    await r2.put('studio/music/track-2.mp3', new Uint8Array(80_000));
    await r2.put('studio/music/track-4.mp3', new Uint8Array(80_000));
    const id = await rawRecording();
    const g = await (await api(`/videos/${id}/clips`)).json() as { music: unknown };
    expect(g.music).toEqual({ on: true, ready: 2, total: 4, configured: true });
    await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' });
    expect((await driveClips(id)).status).toBe('done');
    const jobsOf = () => editor!.seen.filter((s) => s.path === '/jobs' && s.body!.kind === 'clips').map((s) => s.body!.clips as { n: number; args: string[]; files: Record<string, string>; music?: { url: string }; fallback?: { args: string[]; files: Record<string, string> } }[]);
    const jc = jobsOf()[0];
    const tracks = jc.map((c) => /\/music-(\d)\?/.exec(c.music!.url)![1]);
    expect(new Set(tracks)).toEqual(new Set(['2', '4'])); // rotated across the clips
    for (const c of jc) {
      expect(c.music!.url).toMatch(new RegExp(`^${ORIGIN}/studio/blob/${id}/music-[24]\\?e=\\d+&s=[0-9a-f]{40}$`));
      expect(c.args).toEqual(expect.arrayContaining(['-stream_loop', '-1', '{musicStart}', '{music}']));
      expect(c.files[`clip-${c.n}-m.txt`]).toContain('sidechaincompress');
      expect(c.fallback!.args).not.toContain('{music}');
      expect(Object.keys(c.fallback!.files).sort()).toEqual([`clip-${c.n}.ass`, `clip-${c.n}.txt`]);
    }
    // the editor reads the track through its signed link (read only)
    const link = new URL(jc[0].music!.url);
    const got = await call(link.pathname + link.search);
    expect(got.status).toBe(200);
    expect(got.headers.get('content-type')).toBe('audio/mpeg');
    expect((await call(link.pathname + link.search, { method: 'PUT', body: 'x' })).status).toBe(405);
    expect((await call(link.pathname.replace(/music-\d/, 'music-1') + link.search)).status).toBe(404); // the signature is per track
    // off: the next render has no music
    const off = await (await api(`/videos/${id}/clips/music`, { method: 'PUT', body: JSON.stringify({ on: false }) })).json() as { music: { on: boolean } };
    expect(off.music.on).toBe(false);
    await api(`/videos/${id}/clips/1`, { method: 'PATCH', body: JSON.stringify({ hook: 'This is the deal' }) });
    expect((await driveClips(id)).status).toBe('done');
    const again = jobsOf()[1];
    expect(again.map((c) => c.n)).toEqual([1]);
    expect(again[0]).not.toHaveProperty('music');
    expect(events(id)).toEqual(expect.arrayContaining(['Rendering 3 clips at 1080x1920 with music', 'Clips: music off (from the next render)']));
  });

  it('the music library: one missing track per request from ElevenLabs into Studio storage', async () => {
    await setSettings({ ELEVENLABS_API_KEY: 'sk_test_music' });
    const seen: { url: string; body: Record<string, unknown>; key: string | null }[] = [];
    vi.mocked(fetch).mockImplementation(async (input: RequestInfo | URL, init?: RequestInit) => {
      const url = String(input);
      if (!url.startsWith('https://api.elevenlabs.io/v1/music')) return new Response('{"error":"offline"}', { status: 503 });
      seen.push({ url, body: JSON.parse(String(init?.body)), key: new Headers(init?.headers).get('xi-api-key') });
      return new Response(new Uint8Array(120_000), { headers: { 'content-type': 'audio/mpeg' } });
    });
    try {
      const before = await (await api('/music')).json() as { library: { ready: boolean }[]; configured: boolean };
      expect(before.configured).toBe(true);
      expect(before.library.every((t) => !t.ready)).toBe(true);
      const r = await (await api('/music', { method: 'POST', body: '{}' })).json() as { made: string; missing: number };
      expect(r).toMatchObject({ made: 'track-1', missing: 3 });
      expect(seen[0]).toMatchObject({ url: 'https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192', key: 'sk_test_music', body: { music_length_ms: 90000, model_id: 'music_v1', force_instrumental: true } });
      expect(r2.objs.has('studio/music/track-1.mp3')).toBe(true);
      // a refused prompt or key: a plain error, nothing stored
      vi.mocked(fetch).mockImplementation(async () => new Response(JSON.stringify({ detail: { status: 'bad_prompt', message: 'The prompt names an artist.' } }), { status: 400 }));
      const bad = await api('/music', { method: 'POST', body: '{}' });
      expect(bad.status).toBe(409);
      expect(((await bad.json()) as { error: string }).error).toBe('ElevenLabs music failed (400): The prompt names an artist.');
      expect(r2.objs.has('studio/music/track-2.mp3')).toBe(false);
    } finally {
      vi.mocked(fetch).mockImplementation(async () => new Response('{"error":"offline"}', { status: 503 }));
    }
  });

  it('refused while recording, without the editor, and while the automatic edit works on it', async () => {
    ai = fakeAi();
    await setSettings({ STUDIO_AUTO_EDIT: 'off' });
    const id = await record();
    expect(((await (await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' })).json()) as { error: string }).error).toBe('The recording is still uploading.');
    await api(`/uploads/${id}/complete`, { method: 'POST', body: JSON.stringify({ duration_s: 60 }) });
    await settle();
    const r = await (await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' })).json() as { error: string };
    expect(r.error).toMatch(/Not available here: the editor container not connected/);
    const g = await (await api(`/videos/${id}/clips`)).json() as Record<string, unknown>;
    expect(g).toMatchObject({ canMake: false, reason: expect.stringMatching(/editor container/) });
    editor = fakeEditor(r2);
    sdb.prepare("UPDATE studio_videos SET status = 'rendering' WHERE id = ?").run(id);
    expect(((await (await api(`/videos/${id}/clips`, { method: 'POST', body: '{}' })).json()) as { error: string }).error).toBe('The automatic edit is working on this video. Wait until it is done.');
  });
});
