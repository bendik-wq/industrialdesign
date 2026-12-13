import { describe, expect, it } from 'vitest';
import {
  HOOK_MAX_WORDS, OUT_H, OUT_W, VIRAL_MAX_S, VIRAL_MIN_S, buildClipRender, cardLayout, clipAss, clipTarget, hookFromStored, hookLines, hookProblems,
  hookToStored, numbersIn, overall, pickAccent, quoteHook, rulesMoments, safeHook, sentencesOf, sourceCrop, validateMoments, wordCues,
} from '../src/studio/viral';

// G&L Studio viral clips, the pure half: sentences, the moment picker (Claude's picks checked, the rules scorer),
// the hook honesty checks, and the ffmpeg graph for a 1080x1920 clip. The graph itself was run for real in the
// editor image (Docker): see the frames in the commit notes.

/** A made-up talk with word timings (2.6 words a second, a beat after each sentence, a filler with a pause). */
function talk(text: string, start = 1) {
  const words: { w: string; s: number; e: number }[] = [];
  let t = start;
  for (const w of text.split(/\s+/)) {
    const d = 0.18 + w.length * 0.035;
    words.push({ w, s: +t.toFixed(3), e: +(t + d).toFixed(3) });
    t += d + 0.09;
    if (/[.?!]$/.test(w)) t += 0.35;
    if (w === 'Um') t += 1.1;
  }
  return { words, segments: [] };
}
const TEXT = `Most people think you need money to buy a business. You don't. Here's what actually happens in a seller financed deal. The owner is sixty two, tired, and his kids don't want the company. Um so he has two options. He can close the doors and get nothing, or he can sell to someone who pays him over seven years. That second option is where you come in. You put down very little, and the business pays the seller out of its own profit. That's why the deal works for both sides. Now the part nobody tells you. Banks look at one number before anything else. It's the debt service cover, and we want it at 1.5x or better. If the business makes 1.5 dollars for every dollar of debt, you're safe. If it doesn't, walk away. So the real question is not do I have the money. The real question is can this business carry its own purchase price. Answer that, and you have a deal. Most buyers never ask it, and that's why they overpay.`;
const tr = talk(TEXT);
const D = 90;

describe('sentences and the rules scorer', () => {
  it('splits on sentence ends and keeps word indices', () => {
    const s = sentencesOf(tr.words);
    expect(s[0].text).toBe('Most people think you need money to buy a business.');
    expect(s[1].text).toBe("You don't.");
    expect(s[4].text.startsWith('Um so he has')).toBe(true);
    expect(s.every((x, i) => x.i === i && x.e > x.s)).toBe(true);
  });
  it('every rules pick starts on a clean sentence, ends on one, lasts 20 to 59 s, and they never overlap', () => {
    const s = sentencesOf(tr.words);
    const picks = rulesMoments(s, 5);
    expect(picks.length).toBeGreaterThanOrEqual(2);
    for (const p of picks) {
      expect(p.e - p.s).toBeGreaterThanOrEqual(VIRAL_MIN_S);
      expect(p.e - p.s).toBeLessThanOrEqual(VIRAL_MAX_S);
      expect(s[p.a].text).not.toMatch(/^(and|but|so|because|um)\b/i);
      expect(s[p.b].text).toMatch(/[.?!]$/);
      expect(p.score).toBe(overall(p.scores));
    }
    for (let i = 0; i < picks.length; i++) for (let k = i + 1; k < picks.length; k++) expect(picks[i].e <= picks[k].s || picks[k].e <= picks[i].s).toBe(true);
  });
  it('3 clips for short recordings, up to 5 for long ones', () => {
    expect(clipTarget(90)).toBe(3);
    expect(clipTarget(5 * 60)).toBe(4);
    expect(clipTarget(40 * 60)).toBe(5);
  });
});

describe('validating the brain\'s picks', () => {
  it('moves a mid-thought start forward, trims to 59 s, drops overlaps, clamps scores, tops up from the rules', () => {
    const raw = { clips: [
      { start_sentence: 4, end_sentence: 6, scores: { hook: 14, curiosity: 8, specificity: -3, payoff: 7, clarity: 9 }, reason: 'Two options.', hook: { text: 'He can close the doors and get nothing', accent: ['nothing'] } },
      { start_sentence: 10, end_sentence: 99, scores: { hook: 8 }, reason: 'Banks', hook: { text: 'Banks look at one number', accent: ['one'] } },
      { start_sentence: 11, end_sentence: 13, reason: 'overlaps', hook: 'x' },
    ] };
    const s = sentencesOf(tr.words);
    const v = validateMoments(raw, tr, D, 3);
    expect(v.fromBrain).toBe(2);
    const first = v.picks[0];
    expect(s[first.a].text.startsWith('He can close')).toBe(true); // "Um so he has two options." starts mid-thought
    expect(first.out - first.in).toBeGreaterThanOrEqual(VIRAL_MIN_S); // grown by whole sentences
    expect(first.scores).toEqual({ hook: 10, curiosity: 8, specificity: 0, payoff: 7, clarity: 9 });
    expect(first.hook).toEqual({ text: 'He can close the doors and get nothing', accent: ['nothing'] });
    const second = v.picks[1];
    expect(second.out - second.in).toBeLessThanOrEqual(VIRAL_MAX_S + 0.8); // shrunk by whole sentences
    expect(s[second.b].text).toMatch(/[.?!]$/);
    expect(v.issues.join(' ')).toMatch(/overlapping pick was dropped/);
    expect(v.picks.map((p) => p.n)).toEqual(v.picks.map((_, i) => i + 1));
    // padding never reaches into the neighbouring sentence
    expect(first.in).toBeGreaterThanOrEqual(s[first.a - 1].e);
  });
  it('a hook with a number nobody said, or words the speaker never used, becomes a quote from the clip', () => {
    const v = validateMoments({ clips: [{ start_sentence: 10, end_sentence: 17, scores: {}, hook: { text: 'How I made $2M in 30 days', accent: ['$2M'] } }] }, tr, D, 1);
    expect(v.picks[0].hook.text).toBe('Banks look at one number before anything else');
    expect(v.issues[0]).toMatch(/hook replaced with a quote/);
    const ok = validateMoments({ clips: [{ start_sentence: 10, end_sentence: 17, scores: {}, hook: { text: 'Banks check one number: 1.5x', accent: ['1.5x'] } }] }, tr, D, 1);
    expect(ok.picks[0].hook).toEqual({ text: 'Banks check one number: 1.5x', accent: ['1.5x'] });
  });
  it('no usable answer at all: the rules scorer with quote hooks', () => {
    const v = validateMoments(null, tr, D, 3);
    expect(v.fromBrain).toBe(0);
    expect(v.picks.length).toBeGreaterThan(0);
    for (const p of v.picks) expect(p.hook.text.split(/\s+/).length).toBeLessThanOrEqual(HOOK_MAX_WORDS);
  });
});

describe('hook honesty', () => {
  const said = 'Book a strategy call and we will look at your numbers. Most buyers overpay by 30 percent because nobody checks the debt cover.';
  it('refuses a free call, fake urgency, guarantees, speaking as Josh and invented numbers', () => {
    expect(hookProblems({ text: 'Book your free strategy call', accent: [] }, said).join()).toMatch(/never called "free"/);
    expect(hookProblems({ text: 'Last chance to stop overpaying', accent: [] }, said).join()).toMatch(/urgency/);
    expect(hookProblems({ text: 'Guaranteed: never overpay again', accent: [] }, said).join()).toMatch(/guarantees/i);
    expect(hookProblems({ text: "I'm Josh and buyers overpay", accent: [] }, said).join()).toMatch(/Josh/);
    expect(hookProblems({ text: 'Buyers overpay by 50 percent', accent: [] }, said).join()).toMatch(/number 50 is not said/);
    expect(hookProblems({ text: 'Unlock passive wealth with acquisitions', accent: [] }, said).join()).toMatch(/does not say/);
    expect(hookProblems({ text: 'Most buyers overpay by 30 percent', accent: ['30'] }, said)).toEqual([]);
    expect(hookProblems({ text: 'Why most buyers overpay', accent: [] }, said)).toEqual([]);
  });
  it('the owner may write freely, but never a free call or as Josh', () => {
    expect(hookProblems({ text: 'Stop guessing what a business is worth', accent: [] }, said, { owner: true })).toEqual([]);
    expect(hookProblems({ text: 'Free call with me this week', accent: [] }, said, { owner: true }).length).toBeGreaterThan(0);
  });
  it('numbers are compared in any spelling', () => {
    expect([...numbersIn('sixty two, $2,400,000 and 1.5x, five')].sort()).toEqual(['1.5', '2', '2400000', '5', '60'].sort());
  });
  it('quote hooks: lead-ins dropped, cut at a comma or 7 words with an ellipsis, never "free"', () => {
    expect(quoteHook('So, look, most people think you need money to buy a business.').text).toBe('Most people think you need money to…');
    expect(quoteHook('The owner is sixty two, tired, and his kids want out.').text).toBe('The owner is sixty two, tired');
    expect(quoteHook('Here is your free audit of the books today.').text).not.toMatch(/free/i);
  });
  it('accent words: marked, wanted, else the number or the longest word; stored with *stars* and back', () => {
    expect(pickAccent('Banks check one number: 1.5x', ['banks'])).toEqual(['Banks']);
    expect(pickAccent('Banks check one number: 1.5x', null)).toEqual(['1.5x']);
    expect(pickAccent('Why most buyers overpay', null)).toEqual(['overpay']);
    const h = { text: 'Why most buyers overpay', accent: ['overpay'] };
    expect(hookToStored(h)).toBe('Why most buyers *overpay*');
    expect(hookFromStored('Why most buyers *overpay*')).toEqual(h);
    expect(safeHook({ text: 'Why most buyers overpay!', accent: 'overpay' }, said).hook).toEqual(h);
  });
  it('two balanced lines, no lonely word', () => {
    const l = hookLines({ text: "You don't need money to buy a business", accent: ['money'] });
    expect(l.length).toBe(2);
    expect(l.map((x) => x.map((w) => w.w).join(' '))).toEqual(["You don't need money", 'to buy a business']);
    expect(l[0].find((w) => w.w === 'money')?.accent).toBe(true);
    expect(hookLines({ text: 'Why buyers overpay', accent: [] }).length).toBe(1);
  });
});

describe('the clip render (ffmpeg)', () => {
  const hook = { text: "You don't need money to buy a business", accent: ['money'] };
  const land = { width: 3840, height: 2160, hasAudio: true };
  it('reads only the clip (-ss and -t before -i), 1080x1920 H.264 high + AAC, faststart, loudness normalised', () => {
    const r = buildClipRender({ n: 2, in: 12.5, out: 52.25, hook, probe: land, layout: 'orbit', words: tr.words, silences: [] });
    const i = r.args.indexOf('-i');
    expect(r.args.slice(0, i + 2)).toEqual(['-ss', '12.5', '-t', '39.75', '-i', '{src}']);
    expect(r.args).toEqual(expect.arrayContaining(['libx264', 'high', 'yuv420p', 'aac', '+faststart', '{dir}/clip-2.mp4']));
    expect(r.width).toBe(OUT_W); expect(r.height).toBe(OUT_H);
    const g = r.files['clip-2.txt'];
    expect(g).toContain(`color=c=black:s=${OUT_W}x${OUT_H}`);
    expect(g).toMatch(/geq=lum='255\*clip\(0\.5-\(hypot/); // rounded-corner alpha mask, made once (1 frame, r=1)
    expect(g).toContain('alphamerge');
    expect(g).toMatch(/overlay=x='-w\+w\*t\/[\d.]+':y=0:eval=frame\[bar\]/); // progress bar
    expect(g).toContain('subtitles=filename={dir}/clip-2.ass');
    expect(g).toContain('loudnorm=I=-14:TP=-1.5:LRA=11');
    expect(g).not.toMatch(/gradient|vignette/);
    expect(r.files['clip-2.ass']).toContain('Style: Hook,Inter Display Extra Bold,84');
  });
  it('pauses and filler words inside the clip are cut; the captions follow the cut', () => {
    const s = sentencesOf(tr.words);
    const a = s[3].s - 0.2, b = s[6].e + 0.3; // includes "Um" and its 1.1 s pause
    const r = buildClipRender({ n: 1, in: a, out: b, hook, probe: land, layout: 'orbit', words: tr.words, silences: [{ start: s[4].s - 1.3 + 0.0, end: s[4].s - 0.1 }] });
    expect(r.durationS).toBeLessThan(b - a - 0.5);
    expect(r.files['clip-1.txt']).toMatch(/select='between\(t,/);
    expect(r.files['clip-1.ass']).not.toMatch(/\bUm\b/);
    // no sound: a silent stereo track so the file is still upload-ready
    expect(buildClipRender({ n: 1, in: a, out: b, hook, probe: { ...land, hasAudio: false }, words: tr.words }).files['clip-1.txt']).toContain('anullsrc=r=48000:cl=stereo');
  });
  it('a landscape card: whole frame in a glass card, hook above it, captions in the black below, all inside the safe area', () => {
    const c = cardLayout(land, 'orbit', 2);
    expect(c.crop).toEqual({ w: 3840, h: 2160, x: 0, y: 0 });
    expect(c.vw / c.vh).toBeCloseTo(16 / 9, 1);
    expect(c.bezel).toBeGreaterThan(0);
    expect(c.hookY).toBeGreaterThanOrEqual(OUT_H * 0.08);
    expect(c.hookY + 2 * c.hookSize * 1.08).toBeLessThan(c.barY);
    expect(c.barY).toBeLessThan(c.vy - c.bezel);
    expect(c.capY).toBeGreaterThan(c.vy + c.vh);
    expect(c.capOver).toBe(false);
    expect(c.vx - c.bezel).toBeGreaterThanOrEqual(40);
    expect(c.vx + c.vw + c.bezel).toBeLessThanOrEqual(OUT_W - 40);
    for (const n of [c.vw, c.vh, c.vx, c.vy]) expect(n % 2).toBe(0);
  });
  it('the vertical recorder layout: its own glass cards, cropped above the empty caption band, no second bezel', () => {
    expect(sourceCrop(1080, 1920, 'vertical')).toEqual({ w: 1080, h: 1466, x: 0, y: 50 });
    const c = cardLayout({ width: 1080, height: 1920 }, 'vertical', 2);
    expect(c.bezel).toBe(0);
    expect(c.capOver).toBe(true);
    expect(c.vy + c.vh).toBeLessThanOrEqual(OUT_H * 0.9);
    expect(c.vy).toBeGreaterThan(c.hookY + 2 * c.hookSize);
    // spotlight: a 4:5 window on the face
    expect(sourceCrop(1920, 1080, 'spotlight')).toEqual({ w: 864, h: 1080, x: 336, y: 0 });
  });
  it('captions: 2 to 4 words a cue, never across a sentence end; the current word in the accent colour', () => {
    const words = sentencesOf(tr.words).slice(0, 3).flatMap((x) => tr.words.slice(x.w0, x.w1 + 1));
    const cues = wordCues(words);
    for (const c of cues) { expect(c.length).toBeLessThanOrEqual(4); expect(c.slice(0, -1).some((w) => /[.?!]$/.test(w.w))).toBe(false); }
    const ass = clipAss(hook, words, cardLayout(land, 'orbit', 2), 30);
    expect(ass).toMatch(/Dialogue: 1,0:00:00\.00,.*Hook.*You don't need \{\\c&H3DC8FF&\}money\{\\c&HFFFFFF&\}\\Nto buy a business/);
    const capLines = ass.split('\n').filter((l) => l.includes(',Cap,'));
    expect(capLines.length).toBe(words.length);
    expect(capLines[0]).toMatch(/\{\\c&H3DC8FF&\}Most\{\\c&HFFFFFF&\} people think$/);
  });
});

describe('hook swearing', () => {
  it('the quote fallback drops swear words and the checker flags them', async () => {
    const V = await import('../src/studio/viral');
    const h = V.quoteHook("This new thing we're pushing fuck solves the problem.");
    expect(h.text.toLowerCase()).not.toMatch(/fuck/);
    expect(V.hookProblems({ text: 'This shit works', accent: [] }, 'this shit works')).toContain('No swearing in the hook.');
  });
});
