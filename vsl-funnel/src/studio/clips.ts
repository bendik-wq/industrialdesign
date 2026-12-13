import type { Runtime } from '../app';
import { brainContext } from '../brain/prompt';
import { parseJsonReply } from '../ops/claude';
import { type EditorJob, blobUrl, editorJson, engineStatus } from './editor';
import type { Probe } from './ffmpeg';
import { type Analysis, LINK_TTL, POLL_MS, type TxHooks, claudePlan, plain, studioFlags, transcribeWork } from './pipeline';
import type { Transcript } from './plan';
import { makeNextTrack, musicLibrary, musicOn, pickTrack } from './music';
import { type VideoRow, addEvent, delStatePrefix, getVideo, isActive, iso, parseJson, patchVideo } from './store';
import { type Hook, type ViralPick, VIRAL_MIN_S, buildClipRender, clipTarget, hookFromStored, hookToStored, sentencesOf, validateMoments, viralPrompt } from './viral';

/**
 * G&L Studio: viral clips, the on-demand action ("Make viral clips" in Studio → Pipeline). It works whether or not the
 * automatic edit is on, and never touches the video's own status. One run per video (studio_clip_runs, migration 0097):
 *
 *   transcribing  the same analyse + Whisper path as the automatic edit (src/studio/pipeline.ts transcribeWork),
 *                 skipped when the video already has a transcript
 *   picking       Claude picks 3-5 moments and writes the hooks (else the rules scorer); validated in src/studio/viral.ts
 *   rendering     one container job ("clips") renders every queued clip; each clip succeeds or fails on its own
 *   done | failed
 *
 * Why the old render failed and what is different here: the automatic edit re-encoded the whole recording at source
 * resolution (often 4K, thousands of select terms, an hour of video) in one ffmpeg run whose state lived only in the
 * container's memory, so a container restart or a slow encode lost everything, and the 3682x1810 result did not play
 * in browsers. A clip is at most 59 s at 1080x1920, reads only its own seconds of the raw (-ss before -i over the signed
 * link, or the local copy when the analyse step left one), has a hard time limit and a stall watchdog in the container,
 * retries from a full local copy, and reports per clip, so one bad clip never sinks the others. Errors are kept as
 * plain sentences on the run and on each clip, and shown in the Pipeline sheet.
 */

export type RunStatus = 'transcribing' | 'picking' | 'rendering' | 'done' | 'failed';
export const RUN_ACTIVE: RunStatus[] = ['transcribing', 'picking', 'rendering'];
export interface ClipRun {
  video_id: string; status: RunStatus; progress: number; detail: string | null; error: string | null; failed_stage: string | null;
  brain: string | null; issues: string | null; tries: number; restarts: number; job_started: number | null;
  lease_until: number | null; next_at: number | null; flow_id: string | null; created_at: string; updated_at: string;
}
export interface ClipRow {
  video_id: string; n: number; start_s: number; end_s: number; hook: string; score: number | null; scores_json: string | null; reason: string | null;
  quote: string | null; status: 'queued' | 'rendering' | 'ready' | 'failed'; r2_key: string | null; cover_key: string | null; size: number | null;
  duration_s: number | null; error: string | null; version: number; created_at: string; updated_at: string;
}
export type Advance = { waitMs: number; done: boolean; status?: RunStatus };
const later = (ms: number, status?: RunStatus): Advance => ({ waitMs: ms, done: false, status });
const DONE = (status?: RunStatus): Advance => ({ waitMs: 0, done: true, status });

export const CLIP_TRIES = 3;
const LEASE_MS = 10 * 60_000;
/** A clips job that has not finished in this long is treated as lost (the container sleeps or restarts). */
const JOB_STALE_MS = 45 * 60_000;

export class ClipError extends Error { constructor(msg: string, readonly retryable = true) { super(msg); } }

// ───────────── rows ─────────────

export const getRun = (env: Runtime['env'], id: string) => env.DB.prepare('SELECT * FROM studio_clip_runs WHERE video_id = ?').bind(id).first<ClipRun>();
export async function getClips(env: Runtime['env'], id: string) {
  const { results } = await env.DB.prepare('SELECT * FROM studio_clips WHERE video_id = ? ORDER BY n').bind(id).all<ClipRow>();
  return results;
}
const RUN_COLS = new Set(['status', 'progress', 'detail', 'error', 'failed_stage', 'brain', 'issues', 'tries', 'restarts', 'job_started', 'lease_until', 'next_at', 'flow_id']);
export async function patchRun(env: Runtime['env'], id: string, patch: Partial<Record<keyof ClipRun, unknown>>) {
  const keys = Object.keys(patch).filter((k) => (patch as Record<string, unknown>)[k] !== undefined);
  for (const k of keys) if (!RUN_COLS.has(k)) throw new Error(`studio clips: unknown column ${k}`);
  if (!keys.length) return;
  await env.DB.prepare(`UPDATE studio_clip_runs SET ${keys.map((k) => `${k} = ?`).join(', ')}, updated_at = ? WHERE video_id = ?`)
    .bind(...keys.map((k) => (patch as Record<string, unknown>)[k] as string | number | null), iso(), id).run();
}
const CLIP_COLS = new Set(['hook', 'status', 'r2_key', 'cover_key', 'size', 'duration_s', 'error', 'version']);
export async function patchClip(env: Runtime['env'], id: string, n: number, patch: Partial<Record<keyof ClipRow, unknown>>) {
  const keys = Object.keys(patch).filter((k) => (patch as Record<string, unknown>)[k] !== undefined);
  for (const k of keys) if (!CLIP_COLS.has(k)) throw new Error(`studio clips: unknown column ${k}`);
  if (!keys.length) return;
  await env.DB.prepare(`UPDATE studio_clips SET ${keys.map((k) => `${k} = ?`).join(', ')}, updated_at = ? WHERE video_id = ? AND n = ?`)
    .bind(...keys.map((k) => (patch as Record<string, unknown>)[k] as string | number | null), iso(), id, n).run();
}
const event = (rt: Runtime, id: string, msg: string) => addEvent(rt.env, id, 'clips', msg);
const isRunActive = (s: string | null | undefined) => (RUN_ACTIVE as string[]).includes(String(s));

async function claim(env: Runtime['env'], id: string, now: number) {
  const r = await env.DB.prepare('UPDATE studio_clip_runs SET lease_until = ? WHERE video_id = ? AND (lease_until IS NULL OR lease_until < ?)').bind(now + LEASE_MS, id, now).run();
  return Number((r as { meta?: { changes?: number } }).meta?.changes ?? 0) > 0;
}
const release = (env: Runtime['env'], id: string, nextAt: number | null) => env.DB.prepare('UPDATE studio_clip_runs SET lease_until = NULL, next_at = ? WHERE video_id = ?').bind(nextAt, id).run();

// ───────────── starting ─────────────

/** Why viral clips cannot be made for this video right now (null = they can). */
export function cannotStart(rt: Pick<Runtime, 'env' | 'origin'>, v: VideoRow, run: ClipRun | null): string | null {
  if (!rt.env.STUDIO) return 'Studio storage is not connected here.';
  if (!v.raw_key || v.status === 'recording' || v.upload_id) return 'The recording is still uploading.';
  if (isActive(v.status)) return 'The automatic edit is working on this video. Wait until it is done.';
  if (run && isRunActive(run.status)) return 'Clips are already being made for this video.';
  const eng = engineStatus(rt);
  if (!eng.ready) return eng.detail;
  if (!rt.env.AI && !v.transcript_key) return 'Workers AI (transcripts) is not connected here.';
  return null;
}

/** "Make viral clips": a fresh run (new picks), or `retry` to carry on from where a run failed. */
export async function startClips(rt: Runtime, v: VideoRow, mode: 'new' | 'retry' = 'new'): Promise<{ ok: true; status: RunStatus } | { ok: false; error: string; status: number }> {
  const run = await getRun(rt.env, v.id);
  const why = cannotStart(rt, v, run);
  if (why) return { ok: false, error: why, status: 409 };
  let status: RunStatus;
  const now = iso();
  if (mode === 'retry' && run?.status === 'failed') {
    const from = (run.failed_stage ?? 'transcribing') as RunStatus;
    status = from === 'rendering' ? 'rendering' : from === 'picking' && v.transcript_key ? 'picking' : v.transcript_key ? 'picking' : 'transcribing';
    if (status === 'rendering') await rt.env.DB.prepare("UPDATE studio_clips SET status = 'queued', error = NULL, updated_at = ? WHERE video_id = ? AND status IN ('failed','rendering','queued')").bind(now, v.id).run();
    await event(rt, v.id, `Clips: trying again from ${status}`);
  } else {
    status = v.transcript_key ? 'picking' : 'transcribing';
    await rt.env.DB.prepare('DELETE FROM studio_clips WHERE video_id = ?').bind(v.id).run();
    await event(rt, v.id, v.transcript_key ? 'Making viral clips from the transcript' : 'Making viral clips: transcribing first');
  }
  if (status === 'transcribing') {
    // A clean start for the shared transcription (an old analyse may belong to a container that is gone).
    await delStatePrefix(rt.env, `tx:${v.id}`);
    await patchVideo(rt.env, v.id, { analysis_key: null });
  }
  await rt.env.DB.prepare(
    `INSERT INTO studio_clip_runs (video_id, status, progress, detail, error, failed_stage, tries, restarts, job_started, lease_until, next_at, created_at, updated_at)
     VALUES (?, ?, 0, ?, NULL, NULL, 0, 0, NULL, NULL, NULL, ?, ?)
     ON CONFLICT(video_id) DO UPDATE SET status = excluded.status, created_at = excluded.created_at, progress = 0, detail = excluded.detail, error = NULL, failed_stage = NULL, tries = 0, restarts = 0, job_started = NULL, lease_until = NULL, next_at = NULL, updated_at = excluded.updated_at`,
  ).bind(v.id, status, status === 'transcribing' ? 'Transcribing' : status === 'picking' ? 'Finding the strongest moments' : 'Rendering', now, now).run();
  await kickClips(rt, v.id);
  return { ok: true, status };
}

/** The owner's own hook for one clip: saved and re-rendered (only that clip). */
export async function rehook(rt: Runtime, v: VideoRow, n: number, stored: string): Promise<{ ok: true } | { ok: false; error: string; status: number }> {
  const run = await getRun(rt.env, v.id);
  if (!run) return { ok: false, error: 'Make the clips first.', status: 404 };
  if (isRunActive(run.status)) return { ok: false, error: 'Clips are being made right now. Edit the hook when they are done.', status: 409 };
  const why = cannotStart(rt, v, null);
  if (why) return { ok: false, error: why, status: 409 };
  await patchClip(rt.env, v.id, n, { hook: stored, status: 'queued', error: null });
  await patchRun(rt.env, v.id, { status: 'rendering', progress: 0, detail: `Rendering clip ${n} with the new hook`, error: null, failed_stage: null, tries: 0, restarts: 0, job_started: null, next_at: null, lease_until: null });
  await event(rt, v.id, `Clip ${n}: new hook "${stored.replace(/\*/g, '').slice(0, 80)}", rendering again`);
  await kickClips(rt, v.id);
  return { ok: true };
}

// ───────────── the driver ─────────────

/** Advance one video's clips run once (under its lease). Never throws: errors become retries or a failed run. */
export async function advanceClips(rt: Runtime, id: string, now = Date.now()): Promise<Advance> {
  if (!(await claim(rt.env, id, now))) return later(60_000);
  let res: Advance = later(60_000);
  try {
    const run = await getRun(rt.env, id);
    const v = await getVideo(rt.env, id);
    if (!run || !isRunActive(run.status)) return (res = DONE(run?.status));
    if (!v) { await patchRun(rt.env, id, { status: 'failed', error: 'The recording was removed.', failed_stage: run.status }); return (res = DONE('failed')); }
    try {
      res = await clipStep(rt, v, run);
      if (res.status && res.status !== run.status) await patchRun(rt.env, id, { tries: 0 });
    } catch (e) {
      res = await onClipError(rt, run, e);
    }
    return res;
  } finally {
    await release(rt.env, id, res.done ? null : Date.now() + res.waitMs).catch(() => {});
  }
}

/** Keeps advancing while there is immediate work, for up to `budgetMs`. */
export async function runClipsFor(rt: Runtime, id: string, budgetMs: number): Promise<Advance> {
  const start = Date.now();
  let r: Advance = later(0);
  while (Date.now() - start < budgetMs) {
    r = await advanceClips(rt, id);
    if (r.done || r.waitMs > 2000) return r;
  }
  return r;
}

async function onClipError(rt: Runtime, run: ClipRun, e: unknown): Promise<Advance> {
  const msg = plain(e);
  const retryable = !(e instanceof ClipError) || e.retryable;
  const tries = (run.tries ?? 0) + 1;
  console.error(`studio clips ${run.video_id} ${run.status}: ${msg}`);
  if (retryable && tries < CLIP_TRIES) {
    const wait = 60_000 * 2 ** (tries - 1);
    await patchRun(rt.env, run.video_id, { tries, detail: `Trying again in ${Math.round(wait / 60_000)} min: ${msg}`.slice(0, 300) });
    if (tries === 1) await event(rt, run.video_id, `Clips hit a problem, trying again: ${msg}`);
    return later(wait);
  }
  await patchRun(rt.env, run.video_id, { status: 'failed', error: msg, failed_stage: run.status, detail: null, tries: 0, job_started: null });
  if (run.status === 'rendering') await rt.env.DB.prepare("UPDATE studio_clips SET status = 'failed', error = COALESCE(error, ?), updated_at = ? WHERE video_id = ? AND status IN ('queued','rendering')").bind(msg, iso(), run.video_id).run();
  await event(rt, run.video_id, `Clips stopped: ${msg}`);
  return DONE('failed');
}

async function clipStep(rt: Runtime, v: VideoRow, run: ClipRun): Promise<Advance> {
  if (run.status === 'transcribing') return stepTranscribe(rt, v);
  if (run.status === 'picking') return stepPick(rt, v);
  return stepRender(rt, v, run);
}

async function stepTranscribe(rt: Runtime, v: VideoRow): Promise<Advance> {
  if (v.transcript_key) { await patchRun(rt.env, v.id, { status: 'picking', progress: 0, detail: 'Finding the strongest moments' }); return later(0, 'picking'); }
  const hooks: TxHooks = {
    progress: (p, detail) => patchRun(rt.env, v.id, { progress: p, detail }),
    event: (m) => event(rt, v.id, m),
  };
  const r = await transcribeWork(rt, v, hooks);
  if (!r.done) return later(r.waitMs);
  await event(rt, v.id, r.words ? `Transcribed ${r.words} words` : 'No speech found');
  await patchRun(rt.env, v.id, { status: 'picking', progress: 0, detail: 'Finding the strongest moments' });
  return later(0, 'picking');
}

// ───────────── picking ─────────────

/** Test seam: the hook writer (null = Claude through claudePlan). */
let viralBrain: ((rt: Runtime, ask: { system: string; user: string; model: string }) => Promise<string | null>) | null = null;
export function setViralBrain(b: typeof viralBrain) { viralBrain = b; }

export async function pickMoments(rt: Runtime, title: string, tr: Transcript, duration: number): Promise<{ picks: ViralPick[]; brain: 'claude' | 'rules'; issues: string[] }> {
  const sent = sentencesOf(tr.words);
  const target = clipTarget(duration);
  const issues: string[] = [];
  if (sent.length && (viralBrain || rt.settings.ANTHROPIC_API_KEY)) {
    try {
      const { system: base, user } = viralPrompt(title, sent);
      const said = sent.slice(0, 20).map((s) => s.text).join(' ').slice(0, 600);
      const brain = await brainContext(rt, `Hooks for short viral clips (Reels, Shorts, TikTok) from: ${title} ${said}`, { scope: 'copy', legends: 2, hits: 3, maxChars: 1800 }).catch(() => '');
      const system = brain ? `${base}\n\nBackground for angles and wording (never overrides the honesty rules above):\n${brain}` : base;
      const model = studioFlags(rt).model;
      const text = viralBrain ? await viralBrain(rt, { system, user, model }) : await claudePlan(rt, system, user, model);
      const raw = parseJsonReply<Record<string, unknown>>(text);
      if (raw) {
        const v = validateMoments(raw, tr, duration, target);
        if (v.fromBrain > 0) return { picks: v.picks, brain: 'claude', issues: v.issues };
        issues.push('Claude picked no usable moments');
      } else issues.push('Claude gave no usable answer');
    } catch (e) {
      issues.push(`Claude did not answer (${plain(e).slice(0, 120)})`);
    }
  }
  const v = validateMoments({}, tr, duration, target);
  return { picks: v.picks, brain: 'rules', issues: [...issues, ...v.issues] };
}

async function loadTranscript(rt: Runtime, v: VideoRow): Promise<Transcript> {
  if (!rt.env.STUDIO || !v.transcript_key) throw new ClipError('The transcript is missing.', false);
  return parseJson<Transcript>(await (await rt.env.STUDIO.get(v.transcript_key))?.text(), { words: [], segments: [] });
}

async function stepPick(rt: Runtime, v: VideoRow): Promise<Advance> {
  if (!v.transcript_key) { await patchRun(rt.env, v.id, { status: 'transcribing', detail: 'Transcribing' }); return later(0, 'transcribing'); }
  const tr = await loadTranscript(rt, v);
  const probe = parseJson<Probe | null>(v.probe_json, null);
  const duration = probe?.duration || v.duration_s || 0;
  if (!tr.words.length) throw new ClipError('No speech was found in this recording, so there are no moments to pick.', false);
  if (duration < VIRAL_MIN_S) throw new ClipError('The recording is shorter than 20 seconds, too short for a clip.', false);
  const { picks, brain, issues } = await pickMoments(rt, v.title ?? '', tr, duration);
  if (!picks.length) throw new ClipError('No complete 20 to 59 second moment was found (every run of sentences was too short or too long).', false);
  const at = iso();
  await rt.env.DB.prepare('DELETE FROM studio_clips WHERE video_id = ?').bind(v.id).run();
  for (const p of picks) {
    await rt.env.DB.prepare(
      `INSERT INTO studio_clips (video_id, n, start_s, end_s, hook, score, scores_json, reason, quote, status, version, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'queued', 0, ?, ?)`,
    ).bind(v.id, p.n, p.in, p.out, hookToStored(p.hook), p.score, JSON.stringify(p.scores), p.reason, p.said, at, at).run();
  }
  await patchRun(rt.env, v.id, { status: 'rendering', progress: 0, detail: 'Rendering', brain, issues: issues.length ? issues.join('; ').slice(0, 1000) : null, job_started: null, restarts: 0 });
  await event(rt, v.id, `Picked ${picks.length} moment${picks.length === 1 ? '' : 's'} (${brain === 'claude' ? 'Claude' : 'the rules scorer'}): ${picks.map((p) => `${p.score}/100`).join(', ')}`);
  return later(0, 'rendering');
}

// ───────────── rendering ─────────────

interface ClipsResult { clips: { n: number; ok: boolean; size?: number; duration?: number; error?: string; cover?: boolean; mode?: string; music?: boolean; ms?: number }[] }

/**
 * The container instance for one clips run: its own name per run, so every run starts a fresh instance on the
 * current image (an instance made before a deploy keeps the old image, which does not know the clips job). Each
 * automatic retry gets a fresh one too, so a run that started during a deploy recovers once the rollout lands.
 */
export const clipInstance = (v: Pick<VideoRow, 'id'>, run: Pick<ClipRun, 'created_at' | 'tries'>) => `clips:${v.id}:${run.created_at}:${run.tries ?? 0}`;

async function startClipJob(rt: Runtime, v: VideoRow, run: ClipRun, clips: ClipRow[], restarts: number) {
  const tr = await loadTranscript(rt, v);
  const probe = parseJson<Probe | null>(v.probe_json, null);
  const analysis = v.analysis_key && rt.env.STUDIO ? parseJson<Analysis | null>(await (await rt.env.STUDIO.get(v.analysis_key))?.text(), null) : null;
  const p = { width: probe?.width || v.width || 1920, height: probe?.height || v.height || 1080, hasAudio: probe ? probe.hasAudio : true };
  // Music under the voice (src/studio/music.ts): a ready track per clip, unless the owner turned it off for this video.
  const ready = (await musicOn(rt.env, v.id)) ? (await musicLibrary(rt.env)).filter((t) => t.ready).map((t) => t.n) : [];
  const jobs = await Promise.all(clips.map(async (c) => {
    const hook: Hook = hookFromStored(c.hook);
    const track = pickTrack(ready, v.id, c.n);
    const r = buildClipRender({ n: c.n, in: c.start_s, out: c.end_s, hook, probe: p, layout: v.layout, words: tr.words, silences: analysis?.silences ?? [], music: track !== null });
    return {
      n: c.n, args: r.args, files: r.files, durationS: r.durationS, width: r.width, height: r.height,
      ...(track !== null && r.fallback ? { music: { url: await blobUrl(rt, v.id, `music-${track}`, LINK_TTL) }, fallback: r.fallback } : {}),
      uploadUrl: await blobUrl(rt, v.id, `clip-${c.n}`, LINK_TTL), coverUrl: await blobUrl(rt, v.id, `cover-${c.n}`, LINK_TTL),
    };
  }));
  const body = { id: v.id, kind: 'clips', rawSize: v.raw_size, rawUrl: await blobUrl(rt, v.id, 'raw', LINK_TTL), progressUrl: await blobUrl(rt, v.id, 'progress', LINK_TTL), clips: jobs };
  const r = await editorJson<{ error?: string }>(rt.env, clipInstance(v, run), '/jobs', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) });
  if (r.status === 409) throw new Error(`The editor is busy with this video: ${r.body?.error ?? 'another job is running'}`);
  if (r.status >= 300) throw new Error(`The editor refused the clips: ${r.body?.error ?? r.status}`);
  await rt.env.DB.prepare(`UPDATE studio_clips SET status = 'rendering', error = NULL, updated_at = ? WHERE video_id = ? AND n IN (${clips.map(() => '?').join(',')})`).bind(iso(), v.id, ...clips.map((c) => c.n)).run();
  await patchRun(rt.env, v.id, { job_started: Date.now(), restarts, detail: `Rendering ${clips.length} clip${clips.length === 1 ? '' : 's'}` });
  if (!restarts) await event(rt, v.id, `Rendering ${clips.length} clip${clips.length === 1 ? '' : 's'} at 1080x1920${ready.length ? ' with music' : ''}`);
}

async function stepRender(rt: Runtime, v: VideoRow, run: ClipRun): Promise<Advance> {
  if (!rt.env.STUDIO) throw new Error('Studio storage is not connected here.');
  const all = await getClips(rt.env, v.id);
  const todo = all.filter((c) => c.status === 'queued' || c.status === 'rendering');
  if (!todo.length) return finishRun(rt, v, all);
  if (!run.job_started) { await startClipJob(rt, v, run, todo, 0); return later(POLL_MS); }
  const j = await editorJson<EditorJob<ClipsResult>>(rt.env, clipInstance(v, run), `/jobs/${v.id}`);
  const lost = j.status === 404 || !j.body || (j.body.kind !== 'clips' && j.body.state !== 'running') || (j.body.kind === 'clips' && j.body.started < run.job_started - 60_000);
  if (lost || (j.body?.state === 'running' && Date.now() - run.job_started > JOB_STALE_MS)) {
    if (run.restarts >= 2) throw new Error('The editor stopped three times while rendering the clips.');
    await event(rt, v.id, lost ? 'The editor restarted; rendering the clips again' : 'The clips took too long; starting them again');
    await startClipJob(rt, v, run, todo, run.restarts + 1);
    return later(POLL_MS);
  }
  const body = j.body!;
  if (body.state === 'running') {
    if (body.kind === 'clips') await patchRun(rt.env, v.id, { progress: body.progress || 0, detail: body.detail || 'Rendering' });
    return later(POLL_MS);
  }
  if (body.state === 'failed') { await patchRun(rt.env, v.id, { job_started: null }); throw new Error(`The clips render failed: ${body.error ?? 'unknown error'}`); }
  const results = body.result?.clips ?? [];
  let ready = 0;
  const errors: string[] = [];
  for (const c of todo) {
    const r = results.find((x) => x.n === c.n);
    const key = `clips/${v.id}-${c.n}.mp4`;
    const head = r?.ok ? await rt.env.STUDIO.head(key) : null;
    if (r?.ok && head) {
      ready++;
      const cover = (await rt.env.STUDIO.head(`clips/${v.id}-${c.n}.jpg`)) ? `clips/${v.id}-${c.n}.jpg` : null;
      await patchClip(rt.env, v.id, c.n, { status: 'ready', r2_key: key, cover_key: cover, size: head.size, duration_s: r.duration ?? null, error: null, version: (c.version ?? 0) + 1 });
    } else {
      const err = r?.ok ? 'The clip did not reach Studio storage.' : r?.error ? `The render failed: ${r.error}` : 'The editor did not render this clip.';
      errors.push(`clip ${c.n}: ${err}`);
      await patchClip(rt.env, v.id, c.n, { status: 'failed', error: err.slice(0, 600) });
    }
  }
  await patchRun(rt.env, v.id, { job_started: null });
  if (!ready) {
    // Nothing came out: queue them again and let the backoff retry the whole render.
    await rt.env.DB.prepare(`UPDATE studio_clips SET status = 'queued', updated_at = ? WHERE video_id = ? AND n IN (${todo.map(() => '?').join(',')})`).bind(iso(), v.id, ...todo.map((c) => c.n)).run();
    throw new Error(errors[0] ?? 'No clip was rendered.');
  }
  const timing = results.filter((x) => x.ok && x.ms).map((x) => `${Math.round((x.ms ?? 0) / 1000)} s`).join(', ');
  await event(rt, v.id, `Rendered ${ready} of ${todo.length} clip${todo.length === 1 ? '' : 's'}${timing ? ` (${timing})` : ''}${errors.length ? `; ${errors.join('; ')}` : ''}`.slice(0, 480));
  return finishRun(rt, v, await getClips(rt.env, v.id));
}

async function finishRun(rt: Runtime, v: VideoRow, clips: ClipRow[]): Promise<Advance> {
  const ready = clips.filter((c) => c.status === 'ready').length;
  const failed = clips.filter((c) => c.status === 'failed').length;
  await patchRun(rt.env, v.id, { status: 'done', progress: 1, detail: `${ready} clip${ready === 1 ? '' : 's'} ready${failed ? `, ${failed} failed` : ''}`, error: null, failed_stage: null, job_started: null });
  return DONE('done');
}

// ───────────── kicking and the cron ─────────────

/** Starts (or nudges) a clips run: a Workflow instance when the binding exists, else a short run now. */
export async function kickClips(rt: Runtime, id: string) {
  const flow = rt.env.STUDIO_FLOW;
  if (flow) {
    try {
      const inst = await flow.create({ id: `${id}-clips-${Date.now().toString(36)}`, params: { id, mode: 'clips' } });
      await patchRun(rt.env, id, { flow_id: inst.id, next_at: null, lease_until: null });
      return;
    } catch (e) {
      console.error('studio clips: workflow start failed, running inline', plain(e));
    }
  }
  rt.waitUntil(runClipsFor(rt, id, 20_000));
}

/** Runs that are not moving (no Workflow, or it stopped): the 5-minute cron carries them on. */
export async function clipsTick(rt: Runtime, flowRunning: (id: string | null) => Promise<boolean>, now = Date.now(), budgetMs = 60_000) {
  const { results } = await rt.env.DB.prepare(
    `SELECT video_id, flow_id FROM studio_clip_runs WHERE status IN ('transcribing','picking','rendering') AND (next_at IS NULL OR next_at <= ?) AND (lease_until IS NULL OR lease_until < ?) ORDER BY updated_at LIMIT 4`,
  ).bind(now, now).all<{ video_id: string; flow_id: string | null }>();
  const started = Date.now();
  let advanced = 0;
  for (const r of results) {
    if (Date.now() - started > budgetMs) break;
    if (await flowRunning(r.flow_id)) continue;
    await runClipsFor(rt, r.video_id, 30_000);
    advanced++;
  }
  // The music library: one missing track a tick once the ElevenLabs key is in (an hour's pause after a failure).
  if (rt.settings.ELEVENLABS_API_KEY && rt.env.STUDIO) await makeNextTrack(rt, { cron: true }).catch((e) => console.error('studio music tick', plain(e)));
  return advanced;
}

// ───────────── for the browser ─────────────

export function publicClip(c: ClipRow) {
  const base = `/admin/api/studio/videos/${c.video_id}/clips/${c.n}`;
  return {
    n: c.n, start_s: c.start_s, end_s: c.end_s, hook: c.hook, score: c.score, scores: parseJson(c.scores_json, null), reason: c.reason, quote: c.quote,
    status: c.status, size: c.size, duration_s: c.duration_s, error: c.error, version: c.version, updated_at: c.updated_at,
    url: c.status === 'ready' || c.r2_key ? `${base}/video?v=${c.version}` : null,
    download_url: c.r2_key ? `${base}/video?download=1&v=${c.version}` : null,
    cover_url: c.cover_key ? `${base}/cover?v=${c.version}` : null,
  };
}
export function publicRun(r: ClipRun | null) {
  if (!r) return null;
  return { status: r.status, progress: r.progress, detail: r.detail, error: r.error, failed_stage: r.failed_stage, brain: r.brain, issues: r.issues, updated_at: r.updated_at, active: isRunActive(r.status) };
}
