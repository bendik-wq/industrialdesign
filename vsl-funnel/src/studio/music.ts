import type { Runtime } from '../app';
import { getState, setState } from './store';

/**
 * G&L Studio: the viral clips' music. A small library of original instrumental tracks (dark, prestigious
 * neoclassical: piano ostinato, strings, cello, a deep sub and restrained drums), generated once with the ElevenLabs
 * Music API into Studio storage (R2, `studio/music/<id>.mp3`) and reused by every clip. The clips job hands the editor a
 * signed link to one track per clip (rotated by clip, offset per video); the editor finds its first strong phrase and
 * mixes it under the voice, ducked by it (src/studio/viral.ts buildClipRender). No key, no track or a failed fetch:
 * the clip renders without music, never fails because of it.
 *
 * The prompts name no show, film, composer or artist (the API refuses those, and the music must be our own).
 * Endpoint (ElevenLabs docs, "Compose music"): POST https://api.elevenlabs.io/v1/music?output_format=…, header
 * xi-api-key, JSON { prompt, music_length_ms, model_id, force_instrumental }, answer: the audio bytes.
 * Not yet called for real from here: the first generation in production is the test.
 */

export const MUSIC_API = 'https://api.elevenlabs.io/v1/music';
export const MUSIC_MODEL = 'music_v1';
export const MUSIC_FORMAT = 'mp3_44100_192';
/** 90 s: room for the strongest phrase to start a 59 s clip without looping. */
export const MUSIC_LENGTH_MS = 90_000;

const STYLE = 'Original dark, prestigious neoclassical score for a high-stakes business drama: a solo piano ostinato in a minor key, layered staccato and legato strings, a cello line, a subtle deep 808 sub bass and restrained hip-hop drums. Wealth, power, boardroom tension, cinematic and polished. Instrumental only, no vocals, no choir.';

export interface MusicTrack { id: string; n: number; name: string; prompt: string }
export const MUSIC_TRACKS: MusicTrack[] = [
  { id: 'track-1', n: 1, name: 'Boardroom', prompt: `${STYLE} C minor, 88 BPM. Opens straight on the piano ostinato with strings already in, the drums enter by bar 3, tension rising steadily to a confident peak.` },
  { id: 'track-2', n: 2, name: 'Ledger', prompt: `${STYLE} D minor, 76 BPM, slower and more restrained: a sparse piano motif, a long cello melody, soft pizzicato, the sub and drums come in early and stay understated. Brooding, expensive, patient.` },
  { id: 'track-3', n: 3, name: 'Takeover', prompt: `${STYLE} F minor, 96 BPM, higher intensity: driving staccato strings over the piano ostinato from the first second, punchy sub hits, crisp drums, rising to a dramatic swell. Ambitious and relentless.` },
  { id: 'track-4', n: 4, name: 'Succession of power', prompt: `${STYLE} B-flat minor, 82 BPM: a stately, regal piano theme with brass-like low strings, a ticking clock-like staccato figure, the sub and drums enter early. Cold, elegant, quietly menacing.` },
];
export const musicKey = (t: Pick<MusicTrack, 'id'>) => `studio/music/${t.id}.mp3`;
export const trackByN = (n: number) => MUSIC_TRACKS.find((t) => t.n === n) ?? null;

/** The ElevenLabs request for one track (pure, unit-tested). */
export function musicRequest(apiKey: string, t: Pick<MusicTrack, 'prompt'>, lengthMs = MUSIC_LENGTH_MS): { url: string; init: RequestInit } {
  return {
    url: `${MUSIC_API}?output_format=${MUSIC_FORMAT}`,
    init: {
      method: 'POST',
      headers: { 'xi-api-key': apiKey, 'content-type': 'application/json', accept: 'audio/mpeg' },
      body: JSON.stringify({ prompt: t.prompt, music_length_ms: lengthMs, model_id: MUSIC_MODEL, force_instrumental: true }),
    },
  };
}

/** A short, plain reason from an ElevenLabs error answer (their JSON has detail.message or detail as a string). */
export function musicError(status: number, body: string): string {
  let msg = body.slice(0, 300);
  try {
    const j = JSON.parse(body) as { detail?: unknown; message?: unknown };
    const d = j.detail as { message?: unknown; status?: unknown } | string | undefined;
    msg = String((typeof d === 'object' && d ? d.message ?? d.status : d) ?? j.message ?? msg);
  } catch { /* not JSON */ }
  if (status === 401 || status === 403) return `ElevenLabs refused the key (${status}): ${msg}`.slice(0, 300);
  return `ElevenLabs music failed (${status}): ${msg}`.slice(0, 300);
}

export interface MusicStatus { id: string; n: number; name: string; ready: boolean; size: number | null }
export async function musicLibrary(env: Runtime['env']): Promise<MusicStatus[]> {
  const bucket = env.STUDIO;
  return Promise.all(MUSIC_TRACKS.map(async (t) => {
    const head = bucket ? await bucket.head(musicKey(t)).catch(() => null) : null;
    return { id: t.id, n: t.n, name: t.name, ready: Boolean(head), size: head?.size ?? null };
  }));
}

/** Generates one track into R2. Throws a plain sentence on failure. */
export async function generateTrack(rt: Pick<Runtime, 'env' | 'settings'>, t: MusicTrack, fetcher: typeof fetch = fetch): Promise<number> {
  const key = rt.settings.ELEVENLABS_API_KEY;
  if (!key) throw new Error('Add the ElevenLabs API key under Integrations → Voice first.');
  if (!rt.env.STUDIO) throw new Error('Studio storage is not connected here.');
  const { url, init } = musicRequest(key, t);
  const res = await fetcher(url, init);
  if (!res.ok) throw new Error(musicError(res.status, await res.text().catch(() => '')));
  const buf = await res.arrayBuffer();
  if (buf.byteLength < 50_000) throw new Error(`ElevenLabs sent only ${buf.byteLength} bytes for ${t.name}.`);
  await rt.env.STUDIO.put(musicKey(t), buf, { httpMetadata: { contentType: 'audio/mpeg' }, customMetadata: { name: t.name, model: MUSIC_MODEL, made: new Date().toISOString() } });
  return buf.byteLength;
}

const LEASE = 'music:lease';
const NEXT = 'music:next';
export const MUSIC_ERROR = 'music:error';

/**
 * Makes the next missing track (or `force` remakes the given one): one per call, so a request or a cron tick never
 * waits for the whole library. A lease keeps two callers from making the same track; after a failure the cron waits
 * an hour (an explicit request does not wait).
 */
export async function makeNextTrack(rt: Pick<Runtime, 'env' | 'settings'>, o: { force?: number; cron?: boolean; fetcher?: typeof fetch; now?: number } = {}): Promise<{ made: string | null; error: string | null; library: MusicStatus[] }> {
  const now = o.now ?? Date.now();
  let library = await musicLibrary(rt.env);
  if (!rt.settings.ELEVENLABS_API_KEY || !rt.env.STUDIO) return { made: null, error: rt.env.STUDIO ? 'Add the ElevenLabs API key under Integrations → Voice first.' : 'Studio storage is not connected here.', library };
  const t = o.force ? trackByN(o.force) : MUSIC_TRACKS.find((x) => !library.find((l) => l.id === x.id)?.ready) ?? null;
  if (!t) return { made: null, error: null, library };
  if (o.cron && Number(await getState(rt.env, NEXT)) > now) return { made: null, error: null, library };
  if (Number(await getState(rt.env, LEASE)) > now) return { made: null, error: 'A track is being made right now. Try again in a minute.', library };
  await setState(rt.env, LEASE, String(now + 5 * 60_000));
  try {
    await generateTrack(rt, t, o.fetcher);
    await setState(rt.env, MUSIC_ERROR, null);
    library = await musicLibrary(rt.env);
    return { made: t.id, error: null, library };
  } catch (e) {
    const msg = e instanceof Error ? e.message : String(e);
    await setState(rt.env, MUSIC_ERROR, msg.slice(0, 300));
    await setState(rt.env, NEXT, String(now + 60 * 60_000));
    console.error('studio music', msg);
    return { made: null, error: msg, library };
  } finally {
    await setState(rt.env, LEASE, null);
  }
}

/** The track for clip n of a video: the ready tracks in turn, starting at a place fixed by the video. */
export function pickTrack(ready: number[], videoId: string, n: number): number | null {
  if (!ready.length) return null;
  const sorted = [...ready].sort((a, b) => a - b);
  let h = 0;
  for (const ch of videoId) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return sorted[(h + n - 1) % sorted.length];
}

/** Music on a video's clips: on unless the owner turned it off (kept in studio_state, no migration). */
export const musicStateKey = (videoId: string) => `clipmusic:${videoId}`;
export async function musicOn(env: Runtime['env'], videoId: string) { return (await getState(env, musicStateKey(videoId))) !== 'off'; }
export const setMusicOn = (env: Runtime['env'], videoId: string, on: boolean) => setState(env, musicStateKey(videoId), on ? null : 'off');
