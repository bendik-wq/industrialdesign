import { auditCopy } from '../content/copy-rules';
import { LOUDNESS, XFADE_FRAMES, snapToFrames } from './ffmpeg';
import { type Range, type Silence, type Transcript, type Word, fillerCuts, keepFrom, silenceCuts, toOutput, total } from './plan';

/**
 * G&L Studio: viral clips. Pure functions only (no I/O), unit-tested in test/studio-viral.test.ts; the driver is
 * src/studio/clips.ts and the container runs the ffmpeg work it is handed (containers/studio-editor/server.mjs, job "clips").
 *
 *  1. Moments: the transcript is split into sentences; Claude (else the rules scorer below) picks 3 to 5 self-contained
 *     moments of 20 to 59 s by SENTENCE INDEX, so every clip starts on a sentence and ends on one (no mid-thought cuts).
 *     Every pick is checked here: inside the recording, right length, no overlap, not starting on "and/but/so".
 *  2. Hook: the headline above the video (max 8 words, 2 lines, plain white). It must be built from what is
 *     said in the clip: every number in it is said in the clip, most of its words are the speaker's words, no "free"
 *     call, no fake urgency, no guarantees or invented results, never "Josh here". A hook that fails falls back to a
 *     quote from the clip's opening line.
 *  3. Render: 1080x1920 H.264/AAC, an editorial black-and-white format. The recording is split into its parts with the
 *     recorder's own geometry (studio-core.js layoutGeometry, mirrored in recorderParts below): the screen becomes a
 *     large glass card cropped to its content (a doc's page column, readable on a phone) with a slow push-in, the face
 *     a smaller glass card under it, the hook in a display serif at the top over a hairline that is also the progress
 *     bar, and word-by-word captions in white (the current word full white, the rest dimmed) beside the face. Pauses
 *     and filler words are cut. Optional music (src/studio/music.ts) sits under the voice, ducked by it; the mix is
 *     normalised to -14 LUFS. Only the clip's seconds are read (-ss before -i) and encoded.
 */

export const VIRAL_MIN_S = 20;
export const VIRAL_MAX_S = 59;
export const VIRAL_MAX_CLIPS = 5;
export const VIRAL_MIN_CLIPS = 3;
export const HOOK_MAX_WORDS = 8;
export const HOOK_MAX_CHARS = 56;
export const OUT_W = 1080;
export const OUT_H = 1920;
export const OUT_FPS = 30;
/** The hook breaks into two lines past this many characters. */
export const HOOK_LINE_CHARS = 22;
/** Fonts: bundled in the editor image (containers/studio-editor/fonts, OFL) and Debian's fonts-inter. */
export const HOOK_FONT = 'Instrument Serif';
export const CAP_FONT = 'Inter Display Semi Bold';
export const FONTS_DIR = '/app/fonts';

const r3 = (n: number) => Math.round(n * 1000) / 1000;
const clamp = (n: number, lo: number, hi: number) => Math.min(hi, Math.max(lo, n));
const t6 = (n: number) => (Math.round(n * 1e6) / 1e6).toFixed(6).replace(/0+$/, '').replace(/\.$/, '');
const even = (n: number) => Math.max(2, Math.round(n / 2) * 2);

// ───────────── sentences ─────────────

export interface Sentence { i: number; s: number; e: number; text: string; w0: number; w1: number }

/** The transcript as sentences (a word ending in . ? ! closes one; so does a pause of 1.2 s or more, or 45 words). */
export function sentencesOf(words: Word[]): Sentence[] {
  const out: Sentence[] = [];
  let start = 0;
  const close = (end: number) => {
    if (end < start) return;
    const ws = words.slice(start, end + 1);
    const text = ws.map((w) => w.w.trim()).join(' ').replace(/\s+/g, ' ').trim();
    if (text) out.push({ i: out.length, s: r3(ws[0].s), e: r3(ws[ws.length - 1].e), text, w0: start, w1: end });
    start = end + 1;
  };
  for (let k = 0; k < words.length; k++) {
    const w = words[k];
    const next = words[k + 1];
    if (/[.?!]["')\]]?$/.test(w.w.trim()) || !next || next.s - w.e >= 1.2 || k - start >= 44) close(k);
  }
  return out;
}

// ───────────── scoring ─────────────

export interface Scores { hook: number; curiosity: number; specificity: number; payoff: number; clarity: number }
export const SCORE_KEYS: (keyof Scores)[] = ['hook', 'curiosity', 'specificity', 'payoff', 'clarity'];
const WEIGHTS: Scores = { hook: 0.3, curiosity: 0.2, specificity: 0.15, payoff: 0.2, clarity: 0.15 };
/** 0–100 from five 0–10 scores. */
export const overall = (s: Scores) => Math.round(SCORE_KEYS.reduce((t, k) => t + clamp(Number(s[k]) || 0, 0, 10) * WEIGHTS[k], 0) * 10);

const MID_RE = /^(and|but|so|because|or|which|that|then|also|plus|like|cause|'cause|anyway|as well)\b/i;
/** Starts mid-thought ("and…", "so…", also after a filler: "Um so…"). */
const MID_THOUGHT = { test: (t: string) => MID_RE.test(t.replace(/^((um+|uh+|erm*|ah+|mm+)[,.]?\s+)+/i, '')) };
const BACK_REF = /^(this|that|it|they|those|these|he|she|them|there)\b(?!'s (?:the|a|how|why|what))/i;
const NUMBER = /(\$\s?\d|\d+(?:[.,]\d+)?\s?(?:%|k\b|m\b|x\b|million|billion|thousand|years?|months?|days?|percent)|\b\d{2,}\b|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|thirty|fifty|hundred|thousand|million|billion)\b)/i;
const CONTRARIAN = /\b(never|nobody|no one|stop|mistake|wrong|myth|actually|truth|most people|instead|don'?t|isn'?t|won'?t|forget|lie|backwards|opposite|harder|easier|wish i|nobody tells)\b/i;
const CURIOUS = /(\?|\bwhy\b|\bhow\b|\bwhat\b|\bhere'?s\b|\bthe reason\b|\bthe one\b|\bthe only\b|\bthe real\b|\bsecret\b|\bmost\b|\bbiggest\b|\bfirst\b)/i;
const PAYOFF = /\b(that'?s (why|how|the)|which means|the point is|the lesson|so the|so you|so if|that is|in other words|the answer|bottom line|here'?s the thing|that'?s it|and that)\b/i;
const YOU = /\b(you|your|you'?re|you'?ll)\b/i;

export interface Candidate { a: number; b: number; s: number; e: number; scores: Scores; score: number; reason: string }

/** Rules scores for the moment from sentence a to sentence b (inclusive). */
export function ruleScores(sent: Sentence[], a: number, b: number): { scores: Scores; reason: string } {
  const first = sent[a].text, last = sent[b].text;
  const all = sent.slice(a, b + 1).map((x) => x.text).join(' ');
  const firstWords = first.split(/\s+/).length;
  const why: string[] = [];
  let hook = 4;
  if (first.endsWith('?')) { hook += 2; why.push('opens with a question'); }
  if (CONTRARIAN.test(first)) { hook += 2; why.push('contrarian opening line'); }
  if (NUMBER.test(first)) { hook += 1.5; why.push('a number in the first line'); }
  if (YOU.test(first)) hook += 1;
  if (firstWords <= 14) hook += 1; else if (firstWords > 28) hook -= 2;
  let curiosity = 3 + (CURIOUS.test(first) ? 3 : 0) + (CURIOUS.test(all) ? 1 : 0) + (first.endsWith('?') ? 2 : 0);
  const nums = (all.match(new RegExp(NUMBER.source, 'gi')) ?? []).length;
  const specificity = 3 + Math.min(6, nums * 2);
  if (nums) why.push(`${nums} specific number${nums === 1 ? '' : 's'}`);
  let payoff = 4 + (PAYOFF.test(all) ? 3 : 0) + (/[.!]$/.test(last) ? 1 : 0) + (last.split(/\s+/).length >= 5 ? 1 : 0);
  if (PAYOFF.test(all)) why.push('lands on a clear point');
  let clarity = 8;
  if (MID_THOUGHT.test(first)) { clarity -= 5; hook -= 2; }
  if (BACK_REF.test(first)) clarity -= 3;
  const dur = sent[b].e - sent[a].s;
  if (dur < 25) payoff -= 1;
  curiosity = clamp(curiosity, 0, 10); payoff = clamp(payoff, 0, 10); clarity = clamp(clarity, 0, 10);
  const scores = { hook: clamp(Math.round(hook), 0, 10), curiosity: Math.round(curiosity), specificity: clamp(specificity, 0, 10), payoff: Math.round(payoff), clarity: Math.round(clarity) };
  return { scores, reason: why.length ? `Rules pick: ${why.slice(0, 3).join(', ')}.` : 'Rules pick: a complete thought of the right length.' };
}

/** Start at sentence a and add whole sentences until the moment is VIRAL_MIN_S..VIRAL_MAX_S long (null if it can't be). */
export function spanFrom(sent: Sentence[], a: number, minS = VIRAL_MIN_S, maxS = VIRAL_MAX_S): number | null {
  let best: number | null = null;
  for (let b = a; b < sent.length; b++) {
    const d = sent[b].e - sent[a].s;
    if (d > maxS) break;
    if (d >= minS) { best = b; if (d >= 30) break; } // aim for 30-45 s: the first end past 30 s
  }
  return best;
}

/** The rules scorer: every sentence start becomes a candidate; the best non-overlapping ones win. */
export function rulesMoments(sent: Sentence[], max = VIRAL_MAX_CLIPS): Candidate[] {
  const cands: Candidate[] = [];
  for (let a = 0; a < sent.length; a++) {
    if (MID_THOUGHT.test(sent[a].text)) continue;
    const b = spanFrom(sent, a);
    if (b === null) continue;
    const { scores, reason } = ruleScores(sent, a, b);
    cands.push({ a, b, s: sent[a].s, e: sent[b].e, scores, score: overall(scores), reason });
  }
  return pickBest(cands, max);
}

function pickBest(cands: Candidate[], max: number): Candidate[] {
  const out: Candidate[] = [];
  for (const c of [...cands].sort((x, y) => y.score - x.score || x.s - y.s)) {
    if (out.length >= max) break;
    if (out.some((o) => c.s < o.e && c.e > o.s)) continue;
    out.push(c);
  }
  return out;
}

/** How many clips a recording of this length should give (3 up to 5). */
export const clipTarget = (durationS: number) => (durationS >= 8 * 60 ? 5 : durationS >= 4 * 60 ? 4 : 3);

// ───────────── hooks ─────────────

/** The headline above the clip: plain white words (no accent colour; *stars* from older hooks are dropped). */
export interface Hook { text: string }

const STOP = new Set('a an the and or but so to of in on at for with is are was were be been it its it\'s this that these those you your i me my we our they their he she his her what why how when who do does did not no if then than as by from about into just very really can will would should could have has had get got more most all any one'.split(' '));
const NUM_WORDS: Record<string, string> = { one: '1', two: '2', three: '3', four: '4', five: '5', six: '6', seven: '7', eight: '8', nine: '9', ten: '10', eleven: '11', twelve: '12', thirteen: '13', fourteen: '14', fifteen: '15', twenty: '20', thirty: '30', forty: '40', fifty: '50', sixty: '60', hundred: '100', thousand: '1000', million: '1000000', billion: '1000000000' };

/** Numbers in a text, normalised ("$2.4M" → 2.4, "five" → 5, "1,000" → 1000), with multipliers spelled out also kept bare. */
export function numbersIn(text: string): Set<string> {
  const out = new Set<string>();
  let t = text.toLowerCase();
  for (let k = 0; k < 4 && /\d,\d{3}/.test(t); k++) t = t.replace(/(\d),(\d{3})/g, '$1$2');
  for (const m of t.matchAll(/\d+(?:\.\d+)?/g)) out.add(String(Number(m[0])));
  for (const w of t.split(/[^a-z]+/)) if (NUM_WORDS[w]) out.add(NUM_WORDS[w]);
  return out;
}
const stem = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '').slice(0, 5);
const contentWords = (text: string) => text.split(/\s+/).map((w) => w.replace(/^[^\p{L}\p{N}$]+|[^\p{L}\p{N}%]+$/gu, '')).filter((w) => w.length >= 3 && !STOP.has(w.toLowerCase()) && !/^\$?\d/.test(w));

const URGENCY = /\b(last chance|limited (time|spots?|places|seats)|hurry|act (now|fast)|before it'?s too late|ends (tonight|today|soon)|urgent|don'?t miss|only \d+ (spots?|places|seats)|right now or never|while (it|you) (still )?can)\b/i;
const RESULTS = /\b(guarantee[ds]?|proven (to|system)|risk[- ]free|testimonial|overnight|get rich|passive income|10x your)\b/i;

/** Problems with a hook (empty = fine). `said` is what is said in the clip; `owner` relaxes the "built from the clip" rules for the owner's own edits. */
export function hookProblems(h: Hook, said: string, o: { owner?: boolean } = {}): string[] {
  const p: string[] = [];
  const text = h.text.replace(/\*/g, '').trim();
  const words = text.split(/\s+/).filter(Boolean);
  if (!words.length) return ['The hook is empty.'];
  if (words.length > (o.owner ? 12 : HOOK_MAX_WORDS)) p.push(`Keep the hook to ${o.owner ? 12 : HOOK_MAX_WORDS} words or fewer.`);
  if (text.length > (o.owner ? 72 : HOOK_MAX_CHARS)) p.push('The hook is too long for two lines.');
  if (/[\u{1F000}-\u{1FAFF}\u{2600}-\u{27BF}#@]/u.test(text)) p.push('No emojis, hashtags or handles in the hook.');
  const saidL = said.toLowerCase();
  if (/\bfree\b/i.test(text) && (/\b(call|session|consult|strategy|chat|meeting)\b/i.test(text) || !/\bfree\b/.test(saidL))) p.push('The call is never called "free".');
  if (/\b(i'?m|i am|this is|it'?s)\s+josh\b|\bjosh here\b/i.test(text) || (/\bjosh\b/i.test(text) && !/\bjosh\b/.test(saidL))) p.push('The hook must not speak as Josh or name him when the clip does not.');
  if (!o.owner && new RegExp(PROFANE.source, 'i').test(text)) p.push('No swearing in the hook.');
  if (URGENCY.test(text) && !URGENCY.test(saidL)) p.push('No made-up urgency.');
  if (RESULTS.test(text) && !RESULTS.test(saidL)) p.push('No guarantees or promised results.');
  for (const i of auditCopy(text)) if (/free|guarantee|emoji|exclamation/.test(i.rule)) p.push(`House rule: ${i.rule.replace(/^house rule: /, '')}.`);
  if (o.owner) return [...new Set(p)];
  const saidNums = numbersIn(said);
  for (const n of numbersIn(text)) if (!saidNums.has(n)) { p.push(`The number ${n} is not said in the clip.`); break; }
  const cw = contentWords(text);
  const saidStems = new Set(said.split(/\s+/).map(stem).filter(Boolean));
  const missing = cw.filter((w) => !saidStems.has(stem(w)));
  if (cw.length && missing.length / cw.length > 0.5) p.push('The hook uses words the speaker does not say in the clip.');
  return [...new Set(p)];
}

const PROFANE = /\b(fuck\w*|shit\w*|bitch\w*|cunt\w*|dick\w*|bullshit|damn|crap)\b/gi;
const LEAD_IN = /^((so|and|but|look|okay|ok|well|now|right|yeah|um|uh|like|you know|i mean|honestly|basically)[,.]?\s+)+/i;
/** The honest fallback: the clip's opening line, quoted, trimmed to a natural break of 8 words or fewer. */
export function quoteHook(said: string): Hook {
  const firstLine = (said.match(/^.*?[.?!](\s|$)/)?.[0] ?? said).trim();
  let line = firstLine.replace(PROFANE, '').replace(/\s{2,}/g, ' ').replace(LEAD_IN, '').replace(/^["'“]+|["'”]+$/g, '').trim();
  line = line.charAt(0).toUpperCase() + line.slice(1);
  let words = line.split(/\s+/).filter(Boolean);
  if (words.length > HOOK_MAX_WORDS) {
    // cut at the last comma inside the first 8 words, else at 7 words with an ellipsis
    const head = words.slice(0, HOOK_MAX_WORDS);
    const comma = head.map((w, i) => (/[,;:]$/.test(w) ? i : -1)).filter((i) => i >= 3).pop();
    words = comma !== undefined ? head.slice(0, comma + 1) : [...words.slice(0, HOOK_MAX_WORDS - 1)];
    const lastW = words.length - 1;
    words[lastW] = words[lastW].replace(/[,;:]$/, '') + (comma !== undefined ? '' : '…');
  }
  let text = words.join(' ').slice(0, HOOK_MAX_CHARS).replace(/[!]+/g, '').replace(/[.,;:]+$/, '');
  if (/\bfree\b/i.test(text)) text = text.replace(/\bfree\b\s*/gi, '');
  return { text };
}

/** A hook from the brain, made safe: cleaned, checked against what is said, else the quote fallback. */
export function safeHook(raw: unknown, said: string): { hook: Hook; issues: string[] } {
  const r = (raw && typeof raw === 'object' ? raw : { text: raw }) as Record<string, unknown>;
  const text = String(r.text ?? r.hook ?? '').replace(/[\u0000-\u001f]+/g, ' ').replace(/[“”]/g, '"').replace(/!/g, '').replace(/\s+/g, ' ').trim().replace(/\.$/, '');
  const hook = { text: text.replace(/\*/g, '').replace(/\s+/g, ' ').trim() };
  const issues = text ? hookProblems(hook, said) : ['no hook'];
  if (!issues.length) return { hook, issues };
  return { hook: quoteHook(said), issues };
}

/** The hook as stored: plain text. Older rows wrapped accent words in *stars*; those are dropped on the way in and out. */
const plainHook = (t: string) => t.replace(/\*/g, '').replace(/\s+/g, ' ').trim();
export const hookToStored = (h: Hook) => plainHook(h.text);
export const hookFromStored = (s: string): Hook => ({ text: plainHook(s) });

/** One line, or two balanced lines when it does not fit on one. */
export function hookLines(h: Hook, maxLine = HOOK_LINE_CHARS): string[][] {
  const ws = plainHook(h.text).split(/\s+/).filter(Boolean);
  const len = (xs: string[]) => xs.join(' ').length;
  if (len(ws) <= maxLine || ws.length < 2) return [ws];
  let best = 1, bestCost = Infinity;
  for (let k = 1; k < ws.length; k++) {
    const a = len(ws.slice(0, k)), b = len(ws.slice(k));
    // balanced, slightly heavier bottom line reads better; never leave a lone short word
    const cost = Math.abs(a - b) + (a > b ? 2 : 0) + (k === 1 || k === ws.length - 1 ? 6 : 0);
    if (cost < bestCost) { bestCost = cost; best = k; }
  }
  return [ws.slice(0, best), ws.slice(best)];
}

// ───────────── the brain's prompt and its answer ─────────────

export const VIRAL_SYSTEM = `You pick the most shareable moments from a talking-head screen recording for Reels, Shorts and TikTok, and write the
headline shown above each clip. The speaker is a G&L M&A Advisory advisor (business acquisitions). You get the transcript as numbered
sentences with times in seconds.
Pick 3 to 5 moments. Each moment:
- is a run of whole sentences [start_sentence .. end_sentence] lasting 20 to 59 seconds;
- starts on a strong first sentence that makes sense with no context (never starts with "and", "but", "so", "this", "that", "it");
- ends on a complete thought or payoff, never mid-explanation; moments never overlap;
- is scored 0-10 on: hook (stops the scroll in 2 seconds), curiosity (opens a gap the clip closes), specificity (concrete numbers,
  contrarian or specific claims), payoff (emotional or practical reward at the end), clarity (understandable alone).
For each moment write the hook: the on-screen headline above the video. Max 8 words, plain words, no emojis, no hashtags, no "!",
no *stars* or other markup (it is set in plain white type). Honesty rules, strictly: build the hook only from what is said in that clip; every number in
the hook must be said in the clip; no invented results, testimonials or promises; no fake urgency or scarcity; never call a call
or strategy session "free"; never write as Josh or claim to be Josh. Curiosity is good, lies are not.
Reply with ONE JSON object and nothing else:
{"clips":[{"start_sentence":n,"end_sentence":n,"scores":{"hook":0-10,"curiosity":0-10,"specificity":0-10,"payoff":0-10,"clarity":0-10},
 "reason":"one plain sentence: why this moment travels","hook":{"text":"..."}}]} strongest first.`;

export function viralPrompt(title: string, sent: Sentence[], maxChars = 150_000): { system: string; user: string } {
  let body = sent.map((x) => `[${x.i}] ${x.s.toFixed(1)}-${x.e.toFixed(1)} ${x.text}`).join('\n');
  if (body.length > maxChars) body = body.slice(0, maxChars);
  return { system: VIRAL_SYSTEM, user: `Recording: ${title || 'untitled'}\nSentences:\n${body || '(no speech found)'}` };
}

export interface ViralPick { n: number; in: number; out: number; hook: Hook; scores: Scores; score: number; reason: string; said: string; a: number; b: number }

const said = (sent: Sentence[], a: number, b: number) => sent.slice(a, b + 1).map((x) => x.text).join(' ');
const asInt = (v: unknown) => (typeof v === 'number' ? Math.round(v) : typeof v === 'string' && /^\s*\d+\s*$/.test(v) ? Number(v) : NaN);

/**
 * The brain's picks, made safe: indices clamped; a moment that starts mid-thought moves to the next clean sentence; too
 * short grows by whole sentences, too long shrinks by whole sentences; overlaps dropped; hooks checked; topped up to
 * the target count with the rules scorer. Times are padded a little so the first and last words are never clipped.
 */
export function validateMoments(raw: unknown, tr: Transcript, duration: number, target = 3): { picks: ViralPick[]; issues: string[]; fromBrain: number } {
  const issues: string[] = [];
  const sent = sentencesOf(tr.words);
  const r = (raw && typeof raw === 'object' ? raw : {}) as Record<string, unknown>;
  const list = (Array.isArray(r.clips) ? r.clips : Array.isArray(r.moments) ? r.moments : []).map((x) => (x && typeof x === 'object' ? x as Record<string, unknown> : {}));
  const chosen: Candidate[] = [];
  const hooks = new Map<string, unknown>();
  const overlaps = (a: number, b: number) => chosen.some((c) => a <= c.b && b >= c.a);
  for (const c of list) {
    if (chosen.length >= VIRAL_MAX_CLIPS) break;
    let a = asInt(c.start_sentence ?? c.start), b = asInt(c.end_sentence ?? c.end);
    if (!Number.isFinite(a) || !Number.isFinite(b) || !sent.length) { issues.push('a pick without sentence numbers was skipped'); continue; }
    a = clamp(a, 0, sent.length - 1); b = clamp(b, a, sent.length - 1);
    while (a < b && MID_THOUGHT.test(sent[a].text)) a++;
    while (b > a && sent[b].e - sent[a].s > VIRAL_MAX_S) b--;
    while (b < sent.length - 1 && sent[b].e - sent[a].s < VIRAL_MIN_S && sent[b + 1].e - sent[a].s <= VIRAL_MAX_S) b++;
    const d = sent[b].e - sent[a].s;
    if (d < VIRAL_MIN_S - 0.01 || d > VIRAL_MAX_S + 0.01) { issues.push(`a pick of ${Math.round(d)} s could not be fitted to 20-59 s`); continue; }
    if (overlaps(a, b)) { issues.push('an overlapping pick was dropped'); continue; }
    const sc = (c.scores && typeof c.scores === 'object' ? c.scores : {}) as Record<string, unknown>;
    const scores = Object.fromEntries(SCORE_KEYS.map((k) => [k, clamp(Math.round(Number(sc[k]) || 0), 0, 10)])) as unknown as Scores;
    const reason = String(c.reason ?? '').replace(/\s+/g, ' ').trim().slice(0, 240);
    chosen.push({ a, b, s: sent[a].s, e: sent[b].e, scores, score: overall(scores), reason: reason || 'Picked by Claude.' });
    hooks.set(`${a}`, c.hook);
  }
  const fromBrain = chosen.length;
  const want = Math.max(Math.min(target, VIRAL_MAX_CLIPS), 1);
  if (chosen.length < want) {
    for (const c of rulesMoments(sent, VIRAL_MAX_CLIPS * 3)) {
      if (chosen.length >= want) break;
      if (overlaps(c.a, c.b)) continue;
      chosen.push(c);
    }
  }
  const picks = chosen.map((c, i) => {
    const text = said(sent, c.a, c.b);
    const h = hooks.has(`${c.a}`) ? safeHook(hooks.get(`${c.a}`), text) : { hook: quoteHook(text), issues: [] };
    if (h.issues.length && hooks.has(`${c.a}`)) issues.push(`clip ${i + 1}: hook replaced with a quote (${h.issues[0]})`);
    const prev = sent[c.a - 1], next = sent[c.b + 1];
    const inT = r3(Math.max(0, prev ? Math.max(prev.e, c.s - 0.25) : c.s - 0.25));
    const outT = r3(Math.min(duration, next ? Math.min(next.s, c.e + 0.45) : c.e + 0.45));
    return { n: i + 1, in: inT, out: outT, hook: h.hook, scores: c.scores, score: c.score, reason: c.reason, said: text.slice(0, 2000), a: c.a, b: c.b };
  });
  return { picks, issues, fromBrain };
}

// ───────────── the recording's parts ─────────────

export interface Box { x: number; y: number; w: number; h: number }
/** A card in a recording: where it sits (canvas pixels), its corner radius, round (a bubble), turned (spotlight). */
export interface Part extends Box { r: number; round: boolean; tilt: number }
/** The screen and the face in a recording, null where the layout has none; faceOver: the face is drawn over the screen. */
export interface RecorderParts { screen: Part | null; face: Part | null; faceOver: boolean }

/** Recorder layouts with a known composition (public/assets/studio-core.js LAYOUTS). */
export const RECORDER_LAYOUTS = ['orbit', 'split', 'spotlight', 'stage', 'vertical', 'cinema', 'float', 'focus', 'solo', 'screen', 'reel', 'bubble'] as const;
const fitIn = (aspect: number, bw: number, bh: number) => { let w = bw, h = bw / aspect; if (h > bh) { h = bh; w = bh * aspect; } return { w, h }; };

/**
 * Where the screen and the face sit in a recording made with the Studio recorder, for its layout and canvas size.
 * A mirror of layoutGeometry in public/assets/studio-core.js (the recorder draws with it; test/studio-viral.test.ts
 * checks the two agree) with the recorder's defaults: the shared screen fills the canvas aspect (the canvas is the
 * screen's own size), a 16:9 camera, the orbit bubble medium in the bottom right. Null for an unknown layout.
 */
export function recorderParts(layout: string | null | undefined, W: number, H: number): RecorderParts | null {
  const P = (x: number, y: number, w: number, h: number, r = 0, round = false, tilt = 0): Part => ({ x, y, w, h, r, round, tilt });
  const full = P(0, 0, W, H);
  let u: number, m: number;
  switch (layout) {
    case 'vertical': {
      u = W / 1080; m = 40 * u;
      const cw = W - 2 * m, top = 72 * u, sh = cw / 1.5, fy = top + sh + 40 * u;
      return { screen: P(m, top, cw, sh, 34 * u), face: P(m, fy, cw, H - H * 0.22 - fy, 34 * u), faceOver: false };
    }
    case 'reel': {
      u = W / 1080; m = 48 * u;
      const rw = W - 2 * m;
      return { screen: P(m, 150 * u, rw, rw / 1.6, 30 * u), face: full, faceOver: false };
    }
    case 'bubble': {
      u = W / 1080; m = 56 * u;
      const bd = 400 * u;
      return { screen: full, face: P(W - m - bd, H * 0.76 - bd, bd, bd, bd / 2, true), faceOver: true };
    }
  }
  u = Math.min(W / 1920, H / 1080);
  const src = W / H, cam = 16 / 9;
  switch (layout) {
    case 'orbit': { const d = 280 * u; m = 44 * u; return { screen: full, face: P(W - m - d, H - m - d, d, d, d / 2, true), faceOver: true }; }
    case 'split': {
      m = 36 * u; const gap = 28 * u;
      const boxW = W * 0.68 - m - gap / 2, top = 96 * u;
      const s = fitIn(src, boxW, H - top - m);
      const sy = Math.max(top, (H - s.h) / 2 + 24 * u);
      const fx = W * 0.68 + gap / 2;
      return { screen: P(m + (boxW - s.w) / 2, sy, s.w, s.h, 22 * u), face: P(fx, m, W - m - fx, H - 2 * m, 28 * u), faceOver: false };
    }
    case 'spotlight': {
      const cx = 0.4 * W, fw = Math.max(W, H * cam) * 1.14, fh = fw / cam;
      const c = fitIn(src, 0.45 * W, 0.62 * H);
      return { face: P(Math.min(0, cx - fw / 2), (H - fh) / 2 - 0.04 * H, fw, fh), screen: P(0.715 * W - c.w / 2, 0.5 * H - c.h / 2, c.w, c.h, 18 * u, false, -17), faceOver: false };
    }
    case 'stage': { m = 48 * u; const pw = 500 * u, ph = (pw * 9) / 16; return { screen: full, face: P(m, H - m - ph, pw, ph, 26 * u), faceOver: true }; }
    case 'cinema': {
      const bh = Math.min(H, W / 2.39), by = (H - bh) / 2;
      m = 40 * u; const iw = 300 * u, ih = (iw * 3) / 4;
      return { screen: P(0, by, W, bh), face: P(W - m - iw, by + bh - m - ih, iw, ih, 18 * u), faceOver: true };
    }
    case 'float': {
      const fc = fitIn(src, W * 0.8, H * 0.78);
      const fx0 = (W - fc.w) / 2 + 40 * u, fy0 = (H - fc.h) / 2 - 10 * u, fd = 270 * u;
      return { screen: P(fx0, fy0, fc.w, fc.h, 26 * u), face: P(Math.max(28 * u, fx0 - fd * 0.42), Math.min(H - 28 * u - fd, fy0 + fc.h - fd * 0.62), fd, fd, fd / 2, true), faceOver: true };
    }
    case 'focus': { m = 52 * u; const pc = fitIn(src, W * 0.4, H * 0.42); return { screen: P(W - m - pc.w, m, pc.w, pc.h, 22 * u), face: full, faceOver: false }; }
    case 'solo': return { screen: null, face: full, faceOver: false };
    case 'screen': return { screen: full, face: null, faceOver: false };
  }
  return null;
}

const area = (b: Box) => Math.max(0, b.w) * Math.max(0, b.h);
const overlaps = (a: Box, b: Box) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;
const within = (b: Box, W: number, H: number): Box => { const x = Math.max(0, b.x), y = Math.max(0, b.y); return { x, y, w: Math.min(W, b.x + b.w) - x, h: Math.min(H, b.y + b.h) - y }; };
const shrink = (b: Box, d: number): Box => ({ x: b.x + d, y: b.y + d, w: b.w - 2 * d, h: b.h - 2 * d });
/** The inside of a recorder card: clear of its rounded corners and glass rim (a round bubble: its inscribed square). */
function cardInner(p: Part, u: number, W: number, H: number): Box {
  const d = p.round ? p.w * 0.15 : p.tilt ? Math.min(p.w, p.h) * 0.1 : p.r ? p.r * 0.3 + 3 * u : 0;
  return within(shrink(p, d), W, H);
}
/** The largest box of aspect A inside reg, as close to centre (cx, cy) as it can be, scaled by z. */
function coverIn(reg: Box, A: number, cx: number, cy: number, z = 1): Box {
  let w = reg.w, h = w / A;
  if (h > reg.h) { h = reg.h; w = h * A; }
  w *= z; h *= z;
  return { x: clamp(cx - w / 2, reg.x, reg.x + reg.w - w), y: clamp(cy - h / 2, reg.y, reg.y + reg.h - h), w, h };
}
/** The parts of reg left of, right of, above and below an obstacle. */
const around = (reg: Box, ob: Box, pad: number): Box[] => [
  { x: reg.x, y: reg.y, w: ob.x - pad - reg.x, h: reg.h },
  { x: ob.x + ob.w + pad, y: reg.y, w: reg.x + reg.w - (ob.x + ob.w + pad), h: reg.h },
  { x: reg.x, y: reg.y, w: reg.w, h: ob.y - pad - reg.y },
  { x: reg.x, y: ob.y + ob.h + pad, w: reg.w, h: reg.y + reg.h - (ob.y + ob.h + pad) },
].filter((b) => b.w > 16 && b.h > 16);
/** Even, whole pixels, inside the frame (yuv420 crops want even sizes). */
function evenCrop(b: Box, W: number, H: number): Box {
  const w = Math.min(W - (W % 2), Math.max(2, Math.floor(b.w / 2) * 2)), h = Math.min(H - (H % 2), Math.max(2, Math.floor(b.h / 2) * 2));
  return { x: clamp(Math.round(b.x / 2) * 2, 0, W - w), y: clamp(Math.round(b.y / 2) * 2, 0, H - h), w, h };
}

/** How much of the screen card's width the clip shows (centred on the content: a doc's page column, not its sidebars). */
export const SCREEN_FRAC = 0.58;
/** Never blow the screen up by more than this (a small screen card shows more of its width instead). */
const MAX_UPSCALE = 1.25;
/** The top of a shared screen is app and browser chrome (tabs, menus, toolbars): cut, so no half-cut menus show. */
export const SCREEN_TOP_TRIM = 0.14;

/**
 * The part of the screen to show on a card CARD_W wide and at most maxH tall: the middle ~58% of its width (a doc's page
 * column), its upper part when it must be cut, kept clear of a face bubble drawn over it.
 */
export function screenCrop(p: Part, face: Part | null, faceOver: boolean, maxH: number, W: number, H: number): Box {
  const u = Math.min(W / 1920, H / 1080, W / 1080);
  const inner = cardInner(p, u, W, H);
  const trim = inner.h * SCREEN_TOP_TRIM;
  const reg = { ...inner, y: inner.y + trim, h: inner.h - trim };
  const frac = clamp(Math.max(SCREEN_FRAC, CARD_W / MAX_UPSCALE / reg.w), 0.2, 1);
  const cw = reg.w * frac, ch = Math.min(reg.h, (cw * maxH) / CARD_W);
  const c: Box = { x: reg.x + (reg.w - cw) / 2, y: reg.y + (reg.h - ch) * 0.3, w: cw, h: ch };
  if (face && faceOver && overlaps(c, face)) {
    // a bubble drawn over the screen: move the window above it, else end it above it, else slide it aside a little
    const pad = 8 * u;
    const above = face.y - pad - reg.y;
    const right = face.x + face.w + pad - c.x, left = c.x + c.w - (face.x - pad);
    if (above >= c.h) c.y = Math.min(c.y, face.y - pad - c.h);
    else if (above >= 0.6 * c.h) { c.y = reg.y; c.h = above; }
    else if (right <= 0.1 * reg.w && c.x + right + c.w <= reg.x + reg.w) c.x += right;
    else if (left <= 0.1 * reg.w && c.x - left >= reg.x) c.x -= left;
  }
  return c;
}

/** The face at aspect A: its card's inside, or for a full-frame camera the face near its centre, clear of the screen card on top. */
export function faceCrop(p: Part, screen: Part | null, faceOver: boolean, A: number, W: number, H: number): Box {
  const u = Math.min(W / 1920, H / 1080, W / 1080);
  const big = area(p) > 0.5 * W * H;
  const reg = big ? within(p, W, H) : cardInner(p, u, W, H);
  // eyes on the upper third; a full-frame camera is pushed in a little
  const cx = clamp(p.x + p.w / 2, reg.x, reg.x + reg.w), cy = p.y + p.h * 0.44;
  const c = coverIn(reg, A, cx, cy, big ? 0.92 : 1);
  if (!screen || faceOver || !overlaps(c, screen)) return c;
  const clear = around(reg, within(screen, W, H), 8 * u).map((r) => coverIn(r, A, cx, cy, 1));
  return clear.sort((a, b) => area(b) - area(a))[0] ?? c;
}

// ───────────── the 9:16 composition ─────────────

export interface ClipProbe { width: number; height: number; hasAudio: boolean }
/** One card on the canvas: the source rectangle it shows, where it sits, its corners, a slow push-in (0 = none). */
export interface Panel { crop: Box; box: Box; radius: number; push: number }
export interface Card {
  /** parts: the screen and the face as two cards; single: one card (unknown layouts, screen-only or face-only) */ kind: 'parts' | 'single';
  main: Panel; face: Panel | null;
  /** hook block: top of the first line */ hookY: number; hookSize: number; hookLineH: number; hookLines: number;
  /** the hairline under the hook, which is also the progress bar */ bar: Box;
  /** captions: left-aligned beside the face card (vertically centred on cap.y), or centred under the card (top at cap.y) */
  cap: { x: number; y: number; align: 'left' | 'center'; size: number };
}

export const SIDE = 40;
export const CARD_W = OUT_W - 2 * SIDE;
export const HOOK_TOP = 200; // clear of the top ~8% (the platforms' own header)
/** The lowest content line: below it the platforms draw the caption, the name and the buttons. */
export const CONTENT_BOTTOM = 1660;
export const FACE_W = 320;
export const FACE_H = 400;
const HOOK_SIZE = 80;
const HOOK_LINE_H = 80;
const HOOK_GAP = 40; // hook to hairline
const BAR_H = 2;
const BAR_GAP = 44; // hairline to the first card
const CARD_GAP = 28;
const RADIUS = 30;
const CAP_SIZE = 50;
const CAP_ROOM = 150; // the caption line under a single card
const PUSH = 0.04; // the screen card's slow push-in over the clip (4%)

/** Where everything goes on the 1080x1920 canvas for this source, recorder layout and hook. */
export function cardLayout(p: Pick<ClipProbe, 'width' | 'height'>, layout: string | null | undefined, hookLineCount: number): Card {
  const W = p.width - (p.width % 2), H = p.height - (p.height % 2);
  const lines = clamp(Math.round(hookLineCount), 1, 2);
  const hookH = lines * HOOK_LINE_H;
  const head = hookH + HOOK_GAP + BAR_H + BAR_GAP;
  const room = CONTENT_BOTTOM - HOOK_TOP - head;
  const parts = recorderParts(layout, W, H);
  const screen = parts?.screen && area(within(parts.screen, W, H)) > 0 ? parts.screen : null;
  const face = parts?.face && area(within(parts.face, W, H)) > 0 ? parts.face : null;
  const place = (used: number) => {
    const hookY = HOOK_TOP + Math.floor(Math.max(0, room - used) / 4) * 2;
    const barY = hookY + hookH + HOOK_GAP;
    return { hookY, barY, top: barY + BAR_H + BAR_GAP };
  };
  const common = { hookSize: HOOK_SIZE, hookLineH: HOOK_LINE_H, hookLines: lines };
  if (screen && face) {
    const crop = evenCrop(screenCrop(screen, face, parts!.faceOver, room - CARD_GAP - FACE_H, W, H), W, H);
    const mh = even((CARD_W * crop.h) / crop.w);
    // a short screen card leaves room: the face card grows into some of it (up to 1.4x), the rest is shared out
    const fh = even(clamp(FACE_H + 0.6 * (room - mh - CARD_GAP - FACE_H), FACE_H, FACE_H * 1.4));
    const fw = even((fh * FACE_W) / FACE_H);
    const { hookY, barY, top } = place(mh + CARD_GAP + fh);
    const faceY = top + mh + CARD_GAP;
    return {
      kind: 'parts', ...common, hookY,
      main: { crop, box: { x: SIDE, y: top, w: CARD_W, h: mh }, radius: RADIUS, push: PUSH },
      face: { crop: evenCrop(faceCrop(face, screen, parts!.faceOver, FACE_W / FACE_H, W, H), W, H), box: { x: SIDE, y: faceY, w: fw, h: fh }, radius: RADIUS, push: 0 },
      bar: { x: SIDE, y: barY, w: CARD_W, h: BAR_H },
      // a cue is at most ~18 characters (wordCues): the size keeps it clear of the platforms' buttons on the right
      cap: { x: SIDE + fw + 44, y: faceY + fh / 2, align: 'left', size: Math.round(clamp((OUT_W - 90 - (SIDE + fw + 44)) / (18 * 0.56), 40, CAP_SIZE)) },
    };
  }
  const maxH = room - CAP_ROOM;
  let crop: Box;
  if (screen) crop = screenCrop(screen, null, false, maxH, W, H);
  else {
    // the face alone (solo), or a recording from elsewhere: a centred window, faces sit a little high
    const reg = face ? within(face, W, H) : { x: 0, y: 0, w: W, h: H };
    const A = face || reg.w < reg.h ? CARD_W / maxH : clamp(reg.w / reg.h, CARD_W / maxH, 1.25);
    crop = coverIn(reg, A, reg.x + reg.w / 2, reg.y + reg.h * (face || reg.w < reg.h ? 0.44 : 0.5), face ? 0.92 : 1);
  }
  crop = evenCrop(crop, W, H);
  const mh = even((CARD_W * crop.h) / crop.w);
  const { hookY, barY, top } = place(mh + CAP_ROOM);
  return {
    kind: 'single', ...common, hookY,
    main: { crop, box: { x: SIDE, y: top, w: CARD_W, h: mh }, radius: RADIUS, push: screen ? PUSH : PUSH * 0.75 },
    face: null,
    bar: { x: SIDE, y: barY, w: CARD_W, h: BAR_H },
    cap: { x: OUT_W / 2, y: top + mh + 64, align: 'center', size: CAP_SIZE },
  };
}

/** Rounded-rectangle coverage (0..1, antialiased) for geq at pixel (X,Y) of a W x H box with radius R. */
const rrDist = (W: number, H: number, R: number) => `(hypot(max(abs(X+0.5-${W / 2})-${W / 2 - R},0),max(abs(Y+0.5-${H / 2})-${H / 2 - R},0))-${R})`;
export const roundedMask = (W: number, H: number, R: number) => `255*clip(0.5-${rrDist(W, H, R)},0,1)`;
/** The glass rim: a 2 px white hairline (30%) just outside a card; the layer is the card plus 2 px a side. */
export const rimAlpha = (W: number, H: number, R: number) => {
  const d = rrDist(W, H, R);
  return `255*0.3*clip(0.5-${d},0,1)*clip(${d}+2.5,0,1)`;
};

const assTime = (s: number) => {
  const cs = Math.max(0, Math.round(s * 100));
  const h = Math.floor(cs / 360000), m = Math.floor((cs % 360000) / 6000), x = Math.floor((cs % 6000) / 100), c = cs % 100;
  return `${h}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}.${String(c).padStart(2, '0')}`;
};
const assSafe = (s: string) => s.replace(/\\/g, '/').replace(/[{}*]/g, '').replace(/\s+/g, ' ').trim();

export interface CapWord { w: string; s: number; e: number }
/** Word-by-word caption cues: 2 to 4 words (max ~18 characters), broken at sentence ends and pauses. */
export function wordCues(words: CapWord[], o: { maxWords?: number; maxChars?: number } = {}): CapWord[][] {
  const maxWords = o.maxWords ?? 4, maxChars = o.maxChars ?? 18;
  const cues: CapWord[][] = [];
  let cur: CapWord[] = [];
  for (const w of words) {
    const prev = cur[cur.length - 1];
    const text = [...cur.map((x) => x.w), w.w].join(' ');
    if (prev && (w.s - prev.e > 0.5 || cur.length >= maxWords || (text.length > maxChars && cur.length >= 2))) { cues.push(cur); cur = []; }
    cur.push(w);
    if (/[.?!]$/.test(w.w)) { cues.push(cur); cur = []; }
  }
  if (cur.length) cues.push(cur);
  // a lone word joins the cue before it when they are close
  const ends = (c: CapWord[]) => /[.?!]$/.test(c[c.length - 1].w);
  for (let i = cues.length - 1; i > 0; i--) if (cues[i].length === 1 && cues[i - 1].length < maxWords && !ends(cues[i - 1]) && cues[i][0].s - cues[i - 1][cues[i - 1].length - 1].e < 0.3) { cues[i - 1].push(...cues[i]); cues.splice(i, 1); }
  return cues;
}

/** Caption alpha: the current word full white, the others white at 55% (ASS alpha is transparency, 0x73 = 45%). */
export const CAP_DIM = '&H73&';
const CAP_ON = '&H00&';

/** The clip's ASS: the hook (fades in, settles 10 px) and the captions, the current word full white, the rest dimmed. */
export function clipAss(hook: Hook, words: CapWord[], card: Card, lenS: number): string {
  const hookText = hookLines(hook).map((ln) => ln.map(assSafe).join(' ')).join('\\N');
  const x = card.cap.align === 'left' ? card.cap.x : OUT_W / 2;
  const an = card.cap.align === 'left' ? 4 : 8;
  const events: string[] = [];
  events.push(`Dialogue: 1,${assTime(0)},${assTime(lenS + 1)},Hook,,0,0,0,,{\\an8\\move(540,${card.hookY + 10},540,${card.hookY},0,700)\\fad(500,0)}${hookText}`);
  const cues = wordCues(words);
  cues.forEach((cue, ci) => {
    const next = cues[ci + 1];
    const cueEnd = Math.min(next ? next[0].s : lenS, cue[cue.length - 1].e + 0.6);
    cue.forEach((w, wi) => {
      const st = wi === 0 ? cue[0].s : w.s;
      const en = wi < cue.length - 1 ? cue[wi + 1].s : cueEnd;
      if (en - st < 0.01) return;
      const text = cue.map((c, k) => (k === wi ? `{\\1a${CAP_ON}}${assSafe(c.w)}{\\1a${CAP_DIM}}` : assSafe(c.w))).join(' ');
      const fade = wi === 0 ? '\\fad(120,0)' : '';
      events.push(`Dialogue: 0,${assTime(st)},${assTime(en)},Cap,,0,0,0,,{\\an${an}\\pos(${x},${Math.round(card.cap.y)})${fade}}${text}`);
    });
  });
  return [
    '[Script Info]', 'ScriptType: v4.00+', `PlayResX: ${OUT_W}`, `PlayResY: ${OUT_H}`, 'ScaledBorderAndShadow: yes', 'WrapStyle: 1', '',
    '[V4+ Styles]',
    'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
    `Style: Hook,${HOOK_FONT},${card.hookSize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,${SIDE + 20},${SIDE + 20},0,1`,
    `Style: Cap,${CAP_FONT},${card.cap.size},&H73FFFFFF,&H73FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,${an},${SIDE},${SIDE + 60},0,1`,
    '',
    '[Events]',
    'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
    ...events,
    '',
  ].join('\n');
}

// ───────────── the render (ffmpeg) ─────────────

/**
 * Music under the voice: normalised to -18 LUFS, then ducked by the voice (about 5 dB: around -23 LUFS while someone
 * talks, measured on the test mix), back up between phrases; faded in over 0.5 s and out over the last 1.5 s.
 */
export const MUSIC = { I: -18, duck: 'threshold=0.1:ratio=3:attack=25:release=450:knee=3:makeup=1', fadeIn: 0.5, fadeOut: 1.5 } as const;

export interface ClipRender {
  n: number; file: string; cover: string; durationS: number; inS: number; lenS: number; args: string[]; files: Record<string, string>; width: number; height: number;
  /** With music: the same clip without it, for when the track cannot be fetched or the mix fails. */
  fallback?: { args: string[]; files: Record<string, string> };
}

/** One card's video: its crop, the push-in (a scale that grows over the clip, then a fixed crop), the rounded mask. */
function panelGraph(input: string, p: Panel, label: string, lenS: number): string[] {
  const { crop: c, box: b } = p;
  const T = t6(Math.max(0.1, lenS));
  const grow = (n: number) => `2*ceil(${n}*(1+${p.push}*t/${T})/2)`;
  const fit = p.push > 0
    ? `scale=w='${grow(b.w)}':h='${grow(b.h)}':eval=frame:flags=lanczos,crop=${b.w}:${b.h}`
    : `scale=${b.w}:${b.h}:flags=lanczos`;
  return [
    `${input}crop=${c.w}:${c.h}:${c.x}:${c.y},${fit},setsar=1,format=yuva420p[${label}0]`,
    `color=c=black:s=${b.w}x${b.h}:r=1:d=1,format=gray,geq=lum='${roundedMask(b.w, b.h, p.radius)}'[${label}m]`,
    `[${label}0][${label}m]alphamerge[${label}]`,
    `color=c=black:s=${b.w + 4}x${b.h + 4}:r=1:d=1,format=rgba,geq=r=255:g=255:b=255:a='${rimAlpha(b.w + 4, b.h + 4, p.radius + 2)}'[${label}r]`,
  ];
}

/**
 * The ffmpeg work for one clip. Placeholders the container fills: {src} (the local raw, or the signed link to it when
 * it is not on this machine's disk), {dir} (the work folder) and, with music, {music} (the track on local disk) and
 * {musicStart} (where its first strong phrase starts, found in the container). Input seeking (-ss before -i) reads
 * only the clip's seconds.
 */
export function buildClipRender(o: { n: number; in: number; out: number; hook: Hook; probe: ClipProbe; layout?: string | null; words: Word[]; silences?: Silence[]; tighten?: boolean; music?: boolean }): ClipRender {
  const n = o.n;
  const lenIn = r3(Math.max(1, o.out - o.in));
  const fps = OUT_FPS;
  // Inside the clip: pauses over 0.6 s and filler words are cut (jump cuts keep it moving).
  const local = (o.words ?? []).filter((w) => w.s >= o.in - 0.05 && w.e <= o.out + 0.05).map((w) => ({ w: w.w, s: r3(w.s - o.in), e: r3(w.e - o.in) }));
  const sil = (o.silences ?? []).map((s) => ({ start: s.start - o.in, end: s.end - o.in })).filter((s) => s.end > 0 && s.start < lenIn);
  const removals = o.tighten === false ? [] : [...silenceCuts(sil), ...fillerCuts(local)];
  let keep: Range[] = snapToFrames(keepFrom(lenIn, removals), fps, lenIn);
  if (!keep.length || total(keep) < lenIn * 0.5) keep = snapToFrames([{ in: 0, out: lenIn }], fps, lenIn);
  const outLen = r3(total(keep));
  const capWords: CapWord[] = local
    .filter((w) => !fillerCuts([w as Word]).length)
    .map((w) => { const s = toOutput(w.s, keep); if (s === null) return null; const e = toOutput(w.e, keep) ?? s + Math.min(0.5, w.e - w.s); return { w: w.w, s: r3(s), e: r3(Math.max(e, s + 0.06)) }; })
    .filter((x): x is CapWord => Boolean(x && x.w));
  const card = cardLayout(o.probe, o.layout, hookLines(o.hook).length);
  const h = 0.5 / fps;
  const terms = keep.map((r) => `between(t,${t6(r.in - h)},${t6(r.out - h)})`);
  const sel = terms.length === 1 && keep[0].in === 0 ? null : terms.join('+');
  const L = t6(outLen);
  const g: string[] = [];
  const head = `[0:v]setpts=PTS-STARTPTS,fps=${fps},${sel ? `select='${sel}',setpts=N/FRAME_RATE/TB,` : ''}`;
  if (card.face) {
    g.push(`${head}split=2[sv][fv]`);
    g.push(...panelGraph('[sv]', card.main, 'scr', outLen), ...panelGraph('[fv]', card.face, 'fac', outLen));
  } else {
    g.push(`${head}null[sv]`);
    g.push(...panelGraph('[sv]', card.main, 'scr', outLen));
  }
  g.push(`color=c=black:s=${OUT_W}x${OUT_H}:r=${fps}:d=${L}[bg]`);
  const on = (base: string, layer: string, b: Box, out: string, repeat = true) => g.push(`${base}${layer}overlay=x=${b.x}:y=${b.y}${repeat ? ':eof_action=repeat' : ''}:format=auto[${out}]`);
  const rim = (b: Box): Box => ({ x: b.x - 2, y: b.y - 2, w: b.w + 4, h: b.h + 4 });
  on('[bg]', '[scrr]', rim(card.main.box), 'c1');
  on('[c1]', '[scr]', card.main.box, 'c2');
  let base = '[c2]';
  if (card.face) {
    on(base, '[facr]', rim(card.face.box), 'c3');
    on('[c3]', '[fac]', card.face.box, 'c4');
    base = '[c4]';
  }
  // the hairline: white at 22% the card's width, full white sliding in from the left over the clip
  const bar = card.bar;
  g.push(`color=c=white@0.22:s=${bar.w}x${bar.h}:r=${fps}:d=${L},format=rgba[trk]`);
  g.push(`color=c=white:s=${bar.w}x${bar.h}:r=${fps}:d=${L},format=rgba[fil]`);
  g.push(`[trk][fil]overlay=x='-w+w*t/${t6(Math.max(0.1, outLen))}':y=0:eval=frame:format=rgb[bar]`);
  g.push(`${base}[bar]overlay=x=${bar.x}:y=${bar.y}:format=auto[c5]`);
  g.push(`[c5]subtitles=filename={dir}/clip-${n}.ass:fontsdir=${FONTS_DIR},format=yuv420p[vout]`);
  const video = g.join(';\n');
  // the voice: the kept parts joined with 2-frame crossfades, cleaned and normalised
  const voice: string[] = [];
  if (o.probe.hasAudio) {
    const d = r3(XFADE_FRAMES / fps);
    voice.push(`[0:a]asetpts=PTS-STARTPTS,aresample=48000,asplit=${keep.length}${keep.map((_, i) => `[i${i}]`).join('')}`);
    keep.forEach((r, i) => voice.push(`[i${i}]atrim=start=${t6(r.in)}:end=${t6(i < keep.length - 1 ? Math.min(lenIn, r.out + d) : r.out)},asetpts=PTS-STARTPTS[s${i}]`));
    let cur = '[s0]';
    for (let i = 1; i < keep.length; i++) { voice.push(`${cur}[s${i}]acrossfade=d=${t6(d)}:c1=tri:c2=tri[x${i}]`); cur = `[x${i}]`; }
    voice.push(`${cur}highpass=f=80,afftdn=nf=-25,loudnorm=I=${LOUDNESS.I}:TP=${LOUDNESS.TP}:LRA=${LOUDNESS.LRA},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=end=${L}[vo]`);
  } else {
    voice.push(`anullsrc=r=48000:cl=stereo,atrim=end=${L}[vo]`);
  }
  const plainAudio = [...voice, '[vo]anull[aout]'].join(';\n');
  // music: from its first strong phrase, at MUSIC.I, faded in and out, ducked under the voice (sidechain keyed by it),
  // then the mix is brought back to -14 LUFS with the same true-peak ceiling
  const fadeOutAt = t6(Math.max(0, outLen - MUSIC.fadeOut));
  const musicAudio = [
    ...voice.slice(0, -1),
    voice[voice.length - 1].replace(/\[vo\]$/, '[vraw]'),
    '[vraw]asplit=2[vo][vkey]',
    `[1:a]asetpts=PTS-STARTPTS,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=end=${t6(outLen + 0.5)},loudnorm=I=${MUSIC.I}:TP=-6:LRA=11,aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,afade=t=in:d=${MUSIC.fadeIn},afade=t=out:st=${fadeOutAt}:d=${MUSIC.fadeOut},apad,atrim=end=${L}[mu]`,
    `[mu][vkey]sidechaincompress=${MUSIC.duck}[duck]`,
    `[vo][duck]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,loudnorm=I=${LOUDNESS.I}:TP=${LOUDNESS.TP}:LRA=${LOUDNESS.LRA},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,atrim=end=${L}[aout]`,
  ].join(';\n');
  const file = `clip-${n}.mp4`;
  const enc = [
    '-map', '[vout]', '-map', '[aout]',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '19', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-r', String(fps), '-g', String(fps * 2),
    '-maxrate', '12M', '-bufsize', '24M',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2',
    '-t', L, '-movflags', '+faststart', '-max_muxing_queue_size', '4096', `{dir}/${file}`,
  ];
  const src = ['-ss', t6(o.in), '-t', t6(lenIn), '-i', '{src}'];
  const ass = clipAss(o.hook, capWords, card, outLen);
  const plain = { args: [...src, '-filter_complex_script', `{dir}/clip-${n}.txt`, ...enc], files: { [`clip-${n}.txt`]: `${video};\n${plainAudio}`, [`clip-${n}.ass`]: ass } };
  const base0 = { n, file, cover: `clip-${n}.jpg`, durationS: outLen, inS: o.in, lenS: lenIn, width: OUT_W, height: OUT_H };
  if (!o.music) return { ...base0, ...plain };
  return {
    ...base0,
    args: [...src, '-stream_loop', '-1', '-ss', '{musicStart}', '-i', '{music}', '-filter_complex_script', `{dir}/clip-${n}-m.txt`, ...enc],
    files: { [`clip-${n}-m.txt`]: `${video};\n${musicAudio}`, [`clip-${n}.ass`]: ass },
    fallback: plain,
  };
}
