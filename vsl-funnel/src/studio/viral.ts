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
 *  2. Hook: the headline above the video (max 8 words, 2 lines, one or two accent words). It must be built from what is
 *     said in the clip: every number in it is said in the clip, most of its words are the speaker's words, no "free"
 *     call, no fake urgency, no guarantees or invented results, never "Josh here". A hook that fails falls back to a
 *     quote from the clip's opening line.
 *  3. Render: 1080x1920 H.264/AAC on pure black: the hook in Inter Display Extra Bold at the top (accent in warm yellow),
 *     the video as a rounded liquid-glass card (flat frosted bezel + hairline rim, alpha masks made once per clip),
 *     a thin progress bar above the card, word-by-word captions (current word in the accent), pauses and filler
 *     words cut, loudness normalised. Only the clip's seconds are read (-ss before -i) and encoded.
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
/** Warm yellow accent (#FFC83D) and white, as ASS colours (&HBBGGRR). */
export const ACCENT_HEX = '#FFC83D';
const ACCENT_ASS = '&H3DC8FF&';
const WHITE_ASS = '&HFFFFFF&';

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

export interface Hook { text: string; accent: string[] }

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

/** Accent words that really are in the hook (1 or 2); else the number or the longest word. */
export function pickAccent(text: string, wanted: unknown): string[] {
  const ws = text.replace(/\*/g, '').split(/\s+/).filter(Boolean);
  const bare = (w: string) => w.replace(/^[^\p{L}\p{N}$]+|[^\p{L}\p{N}%]+$/gu, '');
  const lower = ws.map((w) => bare(w).toLowerCase());
  const marked = [...text.matchAll(/\*([^*]+)\*/g)].flatMap((m) => m[1].split(/\s+/)).map((w) => bare(w)).filter(Boolean);
  const want = (Array.isArray(wanted) ? wanted : typeof wanted === 'string' ? [wanted] : []).flatMap((x) => String(x).split(/\s+/)).map(bare).filter(Boolean);
  const pick = (list: string[]) => [...new Set(list.map((w) => lower.indexOf(w.toLowerCase())).filter((i) => i >= 0))].map((i) => bare(ws[i])).slice(0, 2);
  let out = pick(marked);
  if (!out.length) out = pick(want);
  if (!out.length) {
    const num = ws.map(bare).find((w) => /\d/.test(w));
    if (num) out = [num];
    else {
      const content = ws.map(bare).filter((w) => !STOP.has(w.toLowerCase()) && w.length >= 4);
      const best = content.sort((a, b) => b.length - a.length)[0];
      if (best) out = [best];
    }
  }
  return out;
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
  return { text, accent: pickAccent(text, null) };
}

/** A hook from the brain, made safe: cleaned, checked against what is said, else the quote fallback. */
export function safeHook(raw: unknown, said: string): { hook: Hook; issues: string[] } {
  const r = (raw && typeof raw === 'object' ? raw : { text: raw }) as Record<string, unknown>;
  const text = String(r.text ?? r.hook ?? '').replace(/[\u0000-\u001f]+/g, ' ').replace(/[“”]/g, '"').replace(/!/g, '').replace(/\s+/g, ' ').trim().replace(/\.$/, '');
  const hook = { text, accent: pickAccent(text, r.accent ?? r.accents) };
  const issues = text ? hookProblems(hook, said) : ['no hook'];
  if (!issues.length) return { hook, issues };
  return { hook: quoteHook(said), issues };
}

/** The hook as stored (accent words wrapped in *asterisks*) and back. */
export const hookToStored = (h: Hook) => {
  const acc = new Set(h.accent.map((a) => a.toLowerCase()));
  return h.text.replace(/\*/g, '').split(/\s+/).map((w) => { const b = w.replace(/^[^\p{L}\p{N}$]+|[^\p{L}\p{N}%]+$/gu, ''); return b && acc.has(b.toLowerCase()) ? w.replace(b, `*${b}*`) : w; }).join(' ');
};
export const hookFromStored = (s: string): Hook => ({ text: s.replace(/\*/g, ''), accent: pickAccent(s, null) });

/** Two balanced lines (or one when it fits), each word tagged accent or not. */
export function hookLines(h: Hook, maxLine = 18): { w: string; accent: boolean }[][] {
  const acc = new Set(h.accent.map((a) => a.toLowerCase()));
  const ws = h.text.split(/\s+/).filter(Boolean).map((w) => ({ w, accent: acc.has(w.replace(/^[^\p{L}\p{N}$]+|[^\p{L}\p{N}%]+$/gu, '').toLowerCase()) }));
  const len = (xs: { w: string }[]) => xs.map((x) => x.w).join(' ').length;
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
For each moment write the hook: the on-screen headline above the video. Max 8 words, plain words, no emojis, no hashtags, no "!".
Mark 1 or 2 words for the accent colour. Honesty rules, strictly: build the hook only from what is said in that clip; every number in
the hook must be said in the clip; no invented results, testimonials or promises; no fake urgency or scarcity; never call a call
or strategy session "free"; never write as Josh or claim to be Josh. Curiosity is good, lies are not.
Reply with ONE JSON object and nothing else:
{"clips":[{"start_sentence":n,"end_sentence":n,"scores":{"hook":0-10,"curiosity":0-10,"specificity":0-10,"payoff":0-10,"clarity":0-10},
 "reason":"one plain sentence: why this moment travels","hook":{"text":"...","accent":["word"]}}]} strongest first.`;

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

// ───────────── the render (ffmpeg) ─────────────

export interface ClipProbe { width: number; height: number; hasAudio: boolean }
export interface Card {
  /** source crop */ crop: { w: number; h: number; x: number; y: number };
  /** video size and place on the 1080x1920 canvas */ vw: number; vh: number; vx: number; vy: number;
  /** the glass bezel around it (0 = none: the vertical recorder layout already draws its own glass cards) */ bezel: number; radius: number;
  /** where the captions sit (top of the caption block) and whether they float over the video */ capY: number; capOver: boolean;
  /** hook block */ hookY: number; hookSize: number; hookLines: number;
  /** progress bar */ barX: number; barW: number; barY: number;
}

export const SIDE = 48;
export const HOOK_TOP = 200; // clear of the top ~8% (the platforms' own header)
const BEZEL = 12;
const RADIUS = 40;

/** The source rectangle to show: the vertical layout's cards, a 4:5 window on the face for spotlight, else the whole frame. */
export function sourceCrop(w: number, h: number, layout?: string | null) {
  const ew = w - (w % 2), eh = h - (h % 2);
  if (h > w) {
    if (layout === 'vertical') {
      // studio-core.js layoutGeometry('vertical'): cards from 72/1920 to 78% of the height; the bottom 22% is empty black.
      const y = even(h * 0.026);
      return { w: ew, h: Math.min(eh - y, even(h * 0.79) - y), x: 0, y };
    }
    // any other portrait video: a 3:4 window, a little above centre (faces sit high)
    const ch = Math.min(eh, even((w * 4) / 3));
    return { w: ew, h: ch, x: 0, y: Math.min(eh - ch, even((h - ch) * 0.4)) };
  }
  if (layout === 'spotlight') {
    const cw = even((h * 4) / 5);
    const x = even(clamp(0.4 * w - cw / 2, 0, w - cw));
    return { w: Math.min(cw, ew), h: eh, x, y: 0 };
  }
  return { w: ew, h: eh, x: 0, y: 0 };
}

/** Where everything goes on the 1080x1920 canvas for this source and hook. */
export function cardLayout(p: Pick<ClipProbe, 'width' | 'height'>, layout: string | null | undefined, hookLineCount: number): Card {
  const crop = sourceCrop(p.width, p.height, layout);
  const aspect = crop.w / crop.h;
  const glass = !(p.height > p.width && layout === 'vertical');
  const bezel = glass ? BEZEL : 0;
  const hookSize = 84;
  const lines = Math.max(1, Math.min(2, hookLineCount));
  const hookH = Math.round(lines * hookSize * 1.08);
  const maxW = OUT_W - 2 * SIDE - 2 * bezel;
  const wide = aspect >= 1.2;
  let vw = maxW, vh = vw / aspect;
  if (wide) {
    // a landscape card sits a little above the middle, with the hook above it and the captions in the black below
    vw = even(vw); vh = even(vh);
    const groupTop = Math.round(OUT_H * 0.5 - vh / 2 - bezel - 70);
    const vy = groupTop + bezel;
    const hookY = Math.max(HOOK_TOP + 60, vy - bezel - 64 - hookH);
    return { crop, vw, vh, vx: even((OUT_W - vw) / 2), vy: even(vy), bezel, radius: RADIUS, capY: even(vy + vh + bezel + 96), capOver: false, hookY, hookSize, hookLines: lines, barX: even((OUT_W - vw) / 2) - bezel, barW: vw + 2 * bezel, barY: even(vy - bezel - 30) };
  }
  // tall cards fill the space under the hook; captions float over the lower third of the video
  const top = HOOK_TOP + hookH + 64;
  const bottomLimit = Math.round(OUT_H * 0.9);
  const availH = bottomLimit - top - 2 * bezel;
  if (vh > availH) { vh = availH; vw = vh * aspect; }
  vw = Math.floor(vw / 2) * 2; vh = Math.floor(vh / 2) * 2;
  const vy = Math.floor((top + bezel) / 2) * 2;
  const vx = even((OUT_W - vw) / 2);
  // the vertical layout's own cards sit 40/1080 in from its edges: the bar lines up with them
  const inset = glass ? -bezel : even((vw * 40) / 1080);
  return { crop, vw, vh, vx, vy, bezel, radius: glass ? RADIUS : 0, capY: even(vy + vh * 0.7), capOver: true, hookY: HOOK_TOP, hookSize, hookLines: lines, barX: vx + inset, barW: vw - 2 * inset, barY: even(vy - bezel - 30) };
}

/** Rounded-rectangle coverage (0..1, antialiased) for geq at pixel (X,Y) of a W x H box with radius R. */
const rrDist = (W: number, H: number, R: number) => `(hypot(max(abs(X+0.5-${W / 2})-${W / 2 - R},0),max(abs(Y+0.5-${H / 2})-${H / 2 - R},0))-${R})`;
export const roundedMask = (W: number, H: number, R: number) => `255*clip(0.5-${rrDist(W, H, R)},0,1)`;
/** The liquid-glass bezel: a flat frosted fill (white at 7%) with a hairline rim (white at 34%) on its outer edge. */
export const bezelAlpha = (W: number, H: number, R: number) => {
  const d = rrDist(W, H, R);
  return `255*clip(0.5-${d},0,1)*(0.07+0.27*clip(${d}+2,0,1))`;
};

const assTime = (s: number) => {
  const cs = Math.max(0, Math.round(s * 100));
  const h = Math.floor(cs / 360000), m = Math.floor((cs % 360000) / 6000), x = Math.floor((cs % 6000) / 100), c = cs % 100;
  return `${h}:${String(m).padStart(2, '0')}:${String(x).padStart(2, '0')}.${String(c).padStart(2, '0')}`;
};
const assSafe = (s: string) => s.replace(/\\/g, '/').replace(/[{}]/g, '').replace(/\s+/g, ' ').trim();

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

/** The clip's ASS: the hook (fades in, rises 14 px) and the captions, current word in the accent colour. */
export function clipAss(hook: Hook, words: CapWord[], card: Card, lenS: number): string {
  const lines = hookLines(hook);
  const hookText = lines.map((ln) => ln.map((x) => (x.accent ? `{\\c${ACCENT_ASS}}${assSafe(x.w)}{\\c${WHITE_ASS}}` : assSafe(x.w))).join(' ')).join('\\N');
  const capSize = 72;
  // over video: a soft dark edge (blurred outline) instead of a hard drop shadow; on black: nothing at all
  const outline = card.capOver ? 4 : 0;
  const soft = card.capOver ? '\\blur3' : '';
  const events: string[] = [];
  events.push(`Dialogue: 1,${assTime(0)},${assTime(lenS + 1)},Hook,,0,0,0,,{\\an8\\move(540,${card.hookY + 14},540,${card.hookY},0,260)\\fad(220,0)}${hookText}`);
  const cues = wordCues(words);
  cues.forEach((cue, ci) => {
    const next = cues[ci + 1];
    const cueEnd = Math.min(next ? next[0].s : lenS, cue[cue.length - 1].e + 0.6);
    cue.forEach((w, wi) => {
      const st = wi === 0 ? cue[0].s : w.s;
      const en = wi < cue.length - 1 ? cue[wi + 1].s : cueEnd;
      if (en - st < 0.01) return;
      const text = cue.map((x, k) => (k === wi ? `{\\c${ACCENT_ASS}}${assSafe(x.w)}{\\c${WHITE_ASS}}` : assSafe(x.w))).join(' ');
      const pop = wi === 0 ? '\\fscx90\\fscy90\\t(0,90,\\fscx100\\fscy100)' : '';
      events.push(`Dialogue: 0,${assTime(st)},${assTime(en)},Cap,,0,0,0,,{\\an8\\pos(540,${card.capY})${soft}${pop}}${text}`);
    });
  });
  return [
    '[Script Info]', 'ScriptType: v4.00+', `PlayResX: ${OUT_W}`, `PlayResY: ${OUT_H}`, 'ScaledBorderAndShadow: yes', 'WrapStyle: 1', '',
    '[V4+ Styles]',
    'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
    `Style: Hook,Inter Display Extra Bold,${card.hookSize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,-1,0,1,0,0,8,${SIDE + 24},${SIDE + 24},0,1`,
    `Style: Cap,Inter Extra Bold,${capSize},&H00FFFFFF,&H00FFFFFF,&H30000000,&H64000000,0,0,0,0,100,100,0,0,1,${outline},0,8,${SIDE + 30},${SIDE + 30},0,1`,
    '',
    '[Events]',
    'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text',
    ...events,
    '',
  ].join('\n');
}

export interface ClipRender { n: number; file: string; cover: string; durationS: number; inS: number; lenS: number; args: string[]; files: Record<string, string>; width: number; height: number }

/**
 * The ffmpeg work for one clip. Placeholders the container fills: {src} (the local raw, or the signed link to it when
 * it is not on this machine's disk), {dir} (the work folder). Input seeking (-ss before -i) reads only the clip's seconds.
 */
export function buildClipRender(o: { n: number; in: number; out: number; hook: Hook; probe: ClipProbe; layout?: string | null; words: Word[]; silences?: Silence[]; tighten?: boolean }): ClipRender {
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
  const { crop, vw, vh, vx, vy, bezel, radius } = card;
  const h = 0.5 / fps;
  const terms = keep.map((r) => `between(t,${t6(r.in - h)},${t6(r.out - h)})`);
  const sel = terms.length === 1 && keep[0].in === 0 ? null : terms.join('+');
  const bw = vw + 2 * bezel, bh = vh + 2 * bezel;
  const g: string[] = [];
  g.push(`[0:v]setpts=PTS-STARTPTS,fps=${fps},${sel ? `select='${sel}',setpts=N/FRAME_RATE/TB,` : ''}crop=${crop.w}:${crop.h}:${crop.x}:${crop.y},scale=${vw}:${vh}:flags=lanczos,setsar=1,format=yuva420p[v0]`);
  g.push(`color=c=black:s=${vw}x${vh}:r=1:d=1,format=gray,geq=lum='${roundedMask(vw, vh, Math.max(2, radius - bezel))}'[m]`);
  g.push(`[v0][m]alphamerge[vid]`);
  g.push(`color=c=black:s=${OUT_W}x${OUT_H}:r=${fps}:d=${t6(outLen)}[bg]`);
  let base = '[bg]';
  if (bezel) {
    g.push(`color=c=black:s=${bw}x${bh}:r=1:d=1,format=rgba,geq=r=255:g=255:b=255:a='${bezelAlpha(bw, bh, radius)}'[bz]`);
    g.push(`${base}[bz]overlay=x=${vx - bezel}:y=${vy - bezel}:eof_action=repeat[b1]`);
    base = '[b1]';
  }
  g.push(`${base}[vid]overlay=x=${vx}:y=${vy}:eof_action=repeat:format=auto[b2]`);
  // progress bar: a dark track the card's width, the accent sliding in from the left over the clip's length
  g.push(`color=c=0x262626:s=${card.barW}x6:r=${fps}:d=${t6(outLen)}[trk]`);
  g.push(`color=c=0x${ACCENT_HEX.slice(1)}:s=${card.barW}x6:r=${fps}:d=${t6(outLen)}[fil]`);
  g.push(`[trk][fil]overlay=x='-w+w*t/${t6(Math.max(0.1, outLen))}':y=0:eval=frame[bar]`);
  g.push(`[b2][bar]overlay=x=${card.barX}:y=${card.barY}[b3]`);
  g.push(`[b3]subtitles=filename={dir}/clip-${n}.ass,format=yuv420p[vout]`);
  if (o.probe.hasAudio) {
    const d = r3(XFADE_FRAMES / fps);
    const parts: string[] = [`[0:a]asetpts=PTS-STARTPTS,aresample=48000,asplit=${keep.length}${keep.map((_, i) => `[i${i}]`).join('')}`];
    keep.forEach((r, i) => parts.push(`[i${i}]atrim=start=${t6(r.in)}:end=${t6(i < keep.length - 1 ? Math.min(lenIn, r.out + d) : r.out)},asetpts=PTS-STARTPTS[s${i}]`));
    let cur = '[s0]';
    for (let i = 1; i < keep.length; i++) { parts.push(`${cur}[s${i}]acrossfade=d=${t6(d)}:c1=tri:c2=tri[x${i}]`); cur = `[x${i}]`; }
    parts.push(`${cur}highpass=f=80,afftdn=nf=-25,loudnorm=I=${LOUDNESS.I}:TP=${LOUDNESS.TP}:LRA=${LOUDNESS.LRA},aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,apad,atrim=end=${t6(outLen)}[aout]`);
    g.push(...parts);
  } else {
    g.push(`anullsrc=r=48000:cl=stereo,atrim=end=${t6(outLen)}[aout]`);
  }
  const file = `clip-${n}.mp4`;
  const args = [
    '-ss', t6(o.in), '-t', t6(lenIn), '-i', '{src}',
    '-filter_complex_script', `{dir}/clip-${n}.txt`, '-map', '[vout]', '-map', '[aout]',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '20', '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p', '-r', String(fps), '-g', String(fps * 2),
    '-maxrate', '12M', '-bufsize', '24M',
    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
    '-t', t6(outLen), '-movflags', '+faststart', '-max_muxing_queue_size', '4096', `{dir}/${file}`,
  ];
  return {
    n, file, cover: `clip-${n}.jpg`, durationS: outLen, inS: o.in, lenS: lenIn, args, width: OUT_W, height: OUT_H,
    files: { [`clip-${n}.txt`]: g.join(';\n'), [`clip-${n}.ass`]: clipAss(o.hook, capWords, card, outLen) },
  };
}
