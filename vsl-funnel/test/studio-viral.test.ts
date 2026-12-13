import { describe, expect, it } from 'vitest';
import {
  CAP_DIM, CONTENT_BOTTOM, HOOK_FONT, HOOK_MAX_WORDS, HOOK_TOP, OUT_H, OUT_W, RECORDER_LAYOUTS, SCREEN_FRAC, VIRAL_MAX_S, VIRAL_MIN_S, buildClipRender, cardLayout, clipAss,
  clipTarget, hookFromStored, hookLines, hookProblems, hookToStored, numbersIn, overall, quoteHook, recorderParts, rulesMoments, safeHook, sentencesOf,
  validateMoments, wordCues, type Box,
} from '../src/studio/viral';
import { MUSIC_TRACKS, musicError, musicKey, musicRequest, pickTrack } from '../src/studio/music';
// @ts-expect-error vite raw import of a browser script
import coreSrc from '../public/assets/studio-core.js?raw';
// @ts-expect-error vite raw import of a server module
import editorSrc from '../containers/studio-editor/server.mjs?raw';

const core: { exports: any } = { exports: {} };
new Function('module', coreSrc as string)(core);
const C = core.exports;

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
      { start_sentence: 4, end_sentence: 6, scores: { hook: 14, curiosity: 8, specificity: -3, payoff: 7, clarity: 9 }, reason: 'Two options.', hook: { text: 'He can close the doors and get *nothing*', accent: ['nothing'] } },
      { start_sentence: 10, end_sentence: 99, scores: { hook: 8 }, reason: 'Banks', hook: { text: 'Banks look at one number' } },
      { start_sentence: 11, end_sentence: 13, reason: 'overlaps', hook: 'x' },
    ] };
    const s = sentencesOf(tr.words);
    const v = validateMoments(raw, tr, D, 3);
    expect(v.fromBrain).toBe(2);
    const first = v.picks[0];
    expect(s[first.a].text.startsWith('He can close')).toBe(true); // "Um so he has two options." starts mid-thought
    expect(first.out - first.in).toBeGreaterThanOrEqual(VIRAL_MIN_S); // grown by whole sentences
    expect(first.scores).toEqual({ hook: 10, curiosity: 8, specificity: 0, payoff: 7, clarity: 9 });
    expect(first.hook).toEqual({ text: 'He can close the doors and get nothing' }); // stars and accents dropped: plain white
    const second = v.picks[1];
    expect(second.out - second.in).toBeLessThanOrEqual(VIRAL_MAX_S + 0.8); // shrunk by whole sentences
    expect(s[second.b].text).toMatch(/[.?!]$/);
    expect(v.issues.join(' ')).toMatch(/overlapping pick was dropped/);
    expect(v.picks.map((p) => p.n)).toEqual(v.picks.map((_, i) => i + 1));
    // padding never reaches into the neighbouring sentence
    expect(first.in).toBeGreaterThanOrEqual(s[first.a - 1].e);
  });
  it('a hook with a number nobody said, or words the speaker never used, becomes a quote from the clip', () => {
    const v = validateMoments({ clips: [{ start_sentence: 10, end_sentence: 17, scores: {}, hook: { text: 'How I made $2M in 30 days' } }] }, tr, D, 1);
    expect(v.picks[0].hook.text).toBe('Banks look at one number before anything else');
    expect(v.issues[0]).toMatch(/hook replaced with a quote/);
    const ok = validateMoments({ clips: [{ start_sentence: 10, end_sentence: 17, scores: {}, hook: { text: 'Banks check one number: 1.5x' } }] }, tr, D, 1);
    expect(ok.picks[0].hook).toEqual({ text: 'Banks check one number: 1.5x' });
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
    expect(hookProblems({ text: 'Book your free strategy call' }, said).join()).toMatch(/never called "free"/);
    expect(hookProblems({ text: 'Last chance to stop overpaying' }, said).join()).toMatch(/urgency/);
    expect(hookProblems({ text: 'Guaranteed: never overpay again' }, said).join()).toMatch(/guarantees/i);
    expect(hookProblems({ text: "I'm Josh and buyers overpay" }, said).join()).toMatch(/Josh/);
    expect(hookProblems({ text: 'Buyers overpay by 50 percent' }, said).join()).toMatch(/number 50 is not said/);
    expect(hookProblems({ text: 'Unlock passive wealth with acquisitions' }, said).join()).toMatch(/does not say/);
    expect(hookProblems({ text: 'Most buyers overpay by 30 percent' }, said)).toEqual([]);
    expect(hookProblems({ text: 'Why most buyers overpay' }, said)).toEqual([]);
  });
  it('the owner may write freely, but never a free call or as Josh', () => {
    expect(hookProblems({ text: 'Stop guessing what a business is worth' }, said, { owner: true })).toEqual([]);
    expect(hookProblems({ text: 'Free call with me this week' }, said, { owner: true }).length).toBeGreaterThan(0);
  });
  it('numbers are compared in any spelling', () => {
    expect([...numbersIn('sixty two, $2,400,000 and 1.5x, five')].sort()).toEqual(['1.5', '2', '2400000', '5', '60'].sort());
  });
  it('quote hooks: lead-ins dropped, cut at a comma or 7 words with an ellipsis, never "free"', () => {
    expect(quoteHook('So, look, most people think you need money to buy a business.').text).toBe('Most people think you need money to…');
    expect(quoteHook('The owner is sixty two, tired, and his kids want out.').text).toBe('The owner is sixty two, tired');
    expect(quoteHook('Here is your free audit of the books today.').text).not.toMatch(/free/i);
  });
  it('hooks are plain white words: no accent, *stars* from older rows dropped on the way in and out', () => {
    const h = { text: 'Why most buyers overpay' };
    expect(hookToStored(h)).toBe('Why most buyers overpay');
    expect(hookFromStored('Why most buyers *overpay*')).toEqual(h);
    expect(hookToStored({ text: 'Why *most* buyers overpay' })).toBe('Why most buyers overpay');
    expect(safeHook({ text: 'Why most buyers *overpay*!', accent: 'overpay' }, said).hook).toEqual(h);
    expect(quoteHook('Banks check one number before anything else.')).toEqual({ text: 'Banks check one number before anything else' });
  });
  it('two balanced lines, no lonely word', () => {
    const l = hookLines({ text: "You don't need money to buy a business" });
    expect(l.length).toBe(2);
    expect(l.map((x) => x.join(' '))).toEqual(["You don't need money", 'to buy a business']);
    expect(hookLines({ text: 'Why buyers overpay' }).length).toBe(1);
  });
});

describe('the recording split into its parts', () => {
  it('recorderParts mirrors the recorder (studio-core.js layoutGeometry) for every layout and size', () => {
    expect([...RECORDER_LAYOUTS].sort()).toEqual([...C.IDS].sort());
    for (const id of RECORDER_LAYOUTS) {
      for (const [W, H] of C.isPortrait(id) || id === 'vertical' ? [[1080, 1920], [2160, 3840]] : [[3682, 1810], [1920, 1080], [3840, 2160]]) {
        const g = C.layoutGeometry(id, W, H);
        const p = recorderParts(id, W, H)!;
        const near = (a: Box, b: Box) => { for (const k of ['x', 'y', 'w', 'h'] as const) expect(a[k], `${id} ${W}x${H} ${k}`).toBeCloseTo(b[k], 6); };
        if (g.screen.op > 0.5) near(p.screen!, g.screen); else expect(p.screen, id).toBeNull();
        if (g.face.op > 0.5) near(p.face!, g.face); else expect(p.face, id).toBeNull();
        if (p.face?.round) expect(g.face.r).toBeCloseTo(g.face.w / 2, 6);
        if (p.screen?.tilt) expect(p.screen.tilt).toBe(g.screen.tilt);
      }
    }
    expect(recorderParts('mystery', 1920, 1080)).toBeNull();
    expect(recorderParts(null, 1920, 1080)).toBeNull();
  });
});

describe('the 9:16 composition', () => {
  const inside = (b: Box, W: number, H: number) => b.x >= 0 && b.y >= 0 && b.x + b.w <= W && b.y + b.h <= H;
  const within = (a: Box, b: Box, tol = 0) => a.x >= b.x - tol && a.y >= b.y - tol && a.x + a.w <= b.x + b.w + tol && a.y + a.h <= b.y + b.h + tol;
  const evenBox = (b: Box) => [b.x, b.y, b.w, b.h].every((n) => n % 2 === 0);
  const aspect = (b: Box) => b.w / b.h;
  const SPLIT = { width: 3682, height: 1810 };

  it('split (the real test recording): the doc zoomed to its page column, readable, the face as its own card, no dead gap', () => {
    const c = cardLayout(SPLIT, 'split', 2);
    const g = recorderParts('split', 3682, 1810)!;
    expect(c.kind).toBe('parts');
    // the screen card: the middle ~58% of the screen's width, its top chrome cut, drawn at least 0.7x (the old whole-frame card was 0.26x)
    expect(c.main.crop.w / g.screen!.w).toBeCloseTo(SCREEN_FRAC, 1);
    expect(Math.abs(c.main.crop.x + c.main.crop.w / 2 - (g.screen!.x + g.screen!.w / 2))).toBeLessThan(4);
    expect(within(c.main.crop, g.screen!)).toBe(true);
    expect(c.main.crop.y).toBeGreaterThan(g.screen!.y + g.screen!.h * 0.1);
    expect(c.main.box.w / c.main.crop.w).toBeGreaterThan(0.7);
    expect(c.main.box).toMatchObject({ x: 40, w: 1000 });
    expect(aspect(c.main.box)).toBeCloseTo(aspect(c.main.crop), 2);
    expect(c.main.push).toBeGreaterThan(0);
    // the face: inside the face card, same aspect as its card on the canvas, under the screen card
    expect(within(c.face!.crop, g.face!)).toBe(true);
    expect(aspect(c.face!.box)).toBeCloseTo(aspect(c.face!.crop), 2);
    expect(c.face!.box.y).toBeGreaterThan(c.main.box.y + c.main.box.h);
    // the hook on top, then the hairline, then the cards; everything between the platforms' header and their bottom UI
    expect(c.hookY).toBeGreaterThanOrEqual(HOOK_TOP);
    expect(c.bar.y).toBeGreaterThan(c.hookY + 2 * c.hookLineH);
    expect(c.main.box.y).toBeGreaterThan(c.bar.y + c.bar.h);
    expect(c.face!.box.y + c.face!.box.h).toBeLessThanOrEqual(CONTENT_BOTTOM);
    // no dead gap: the content fills the safe area within a small margin, balanced top and bottom
    const slackTop = c.hookY - HOOK_TOP, slackBottom = CONTENT_BOTTOM - (c.face!.box.y + c.face!.box.h);
    expect(slackTop + slackBottom).toBeLessThan(140);
    expect(Math.abs(slackTop - slackBottom)).toBeLessThan(8);
    // captions beside the face, left-aligned, clear of the buttons on the right
    expect(c.cap).toMatchObject({ align: 'left' });
    expect(c.cap.x).toBeGreaterThan(c.face!.box.x + c.face!.box.w);
    expect(c.cap.x + 18 * 0.56 * c.cap.size).toBeLessThanOrEqual(OUT_W - 80);
    for (const b of [c.main.crop, c.face!.crop]) { expect(inside(b, 3682, 1810)).toBe(true); expect(evenBox(b)).toBe(true); }
    for (const b of [c.main.box, c.face!.box]) { expect(inside(b, OUT_W, OUT_H)).toBe(true); expect(evenBox(b)).toBe(true); }
  });

  it('every recorder layout: crops inside the frame and inside their part, a face bubble never inside the screen crop', () => {
    for (const id of RECORDER_LAYOUTS) {
      const [W, H] = C.isPortrait(id) || id === 'vertical' ? [1080, 1920] : [3682, 1810];
      for (const lines of [1, 2]) {
        const c = cardLayout({ width: W, height: H }, id, lines);
        const g = recorderParts(id, W, H)!;
        expect(c.kind, id).toBe(g.screen && g.face ? 'parts' : 'single');
        expect(inside(c.main.crop, W, H), id).toBe(true);
        if (g.screen) expect(within(c.main.crop, g.screen, 1), id).toBe(true);
        if (c.face) expect(within(c.face.crop, g.face!, 1), id).toBe(true);
        if (g.faceOver && g.face) expect(c.main.crop.y + c.main.crop.h <= g.face.y || c.main.crop.x >= g.face.x + g.face.w || c.main.crop.x + c.main.crop.w <= g.face.x, id).toBe(true);
        // a full-frame camera with the screen card on top: the face crop stays clear of the card
        if (g.face && g.screen && !g.faceOver && g.face.w * g.face.h > 0.5 * W * H) {
          const s = g.screen, f = c.face!.crop;
          expect(f.x + f.w <= s.x || f.x >= s.x + s.w || f.y + f.h <= s.y || f.y >= s.y + s.h, id).toBe(true);
        }
        for (const b of [c.main.box, c.face?.box].filter(Boolean) as Box[]) { expect(inside(b, OUT_W, OUT_H), id).toBe(true); expect(b.y + b.h).toBeLessThanOrEqual(CONTENT_BOTTOM); }
        expect(c.hookY).toBeGreaterThanOrEqual(HOOK_TOP);
      }
    }
  });

  it('screen only, face only and unknown recordings: one card, a sensible centre crop, captions under it', () => {
    const scr = cardLayout(SPLIT, 'screen', 1);
    expect(scr).toMatchObject({ kind: 'single', face: null, cap: { align: 'center' } });
    expect(scr.main.crop.w / 3682).toBeCloseTo(SCREEN_FRAC, 1);
    const solo = cardLayout({ width: 1920, height: 1080 }, 'solo', 2);
    expect(solo.kind).toBe('single');
    expect(aspect(solo.main.box)).toBeLessThan(1); // a portrait window on the face
    const other = cardLayout({ width: 1920, height: 1080 }, null, 2);
    expect(other.kind).toBe('single');
    expect(other.main.crop.h).toBe(1080);
    expect(Math.abs(other.main.crop.x + other.main.crop.w / 2 - 960)).toBeLessThanOrEqual(2);
    const portrait = cardLayout({ width: 1080, height: 1920 }, null, 2);
    expect(portrait.main.crop.w).toBe(1080);
    for (const c of [scr, solo, other, portrait]) {
      expect(c.cap.y).toBeGreaterThan(c.main.box.y + c.main.box.h);
      expect(c.cap.y + 60).toBeLessThanOrEqual(CONTENT_BOTTOM);
    }
  });
});

describe('the clip render (ffmpeg)', () => {
  const hook = { text: "You don't need money to buy a business" };
  const land = { width: 3840, height: 2160, hasAudio: true };
  it('reads only the clip (-ss and -t before -i), 1080x1920 H.264 high + AAC, faststart, loudness normalised', () => {
    const r = buildClipRender({ n: 2, in: 12.5, out: 52.25, hook, probe: land, layout: 'orbit', words: tr.words, silences: [] });
    const i = r.args.indexOf('-i');
    expect(r.args.slice(0, i + 2)).toEqual(['-ss', '12.5', '-t', '39.75', '-i', '{src}']);
    expect(r.args).toEqual(expect.arrayContaining(['libx264', 'high', 'yuv420p', 'aac', '+faststart', '{dir}/clip-2.mp4']));
    expect(r.width).toBe(OUT_W); expect(r.height).toBe(OUT_H);
    expect(r.fallback).toBeUndefined();
    const g = r.files['clip-2.txt'];
    expect(g).toContain(`color=c=black:s=${OUT_W}x${OUT_H}`);
    expect(g).toMatch(/split=2\[sv\]\[fv\]/); // screen and face from the same frames
    expect(g).toMatch(/geq=lum='255\*clip\(0\.5-\(hypot/); // rounded-corner alpha masks, made once (1 frame, r=1)
    expect(g).toContain('alphamerge');
    expect(g).toMatch(/scale=w='2\*ceil\(1000\*\(1\+0\.04\*t\/[\d.]+\)\/2\)':h='[^']+':eval=frame:flags=lanczos,crop=1000:\d+/); // the push-in
    expect(g).toMatch(/color=c=white@0\.22:s=1000x2/); // the hairline
    expect(g).toMatch(/overlay=x='-w\+w\*t\/[\d.]+':y=0:eval=frame:format=rgb\[bar\]/);
    expect(g).toContain('subtitles=filename={dir}/clip-2.ass:fontsdir=/app/fonts');
    expect(g).toContain('loudnorm=I=-14:TP=-1.5:LRA=11');
    expect(g).not.toMatch(/gradient|vignette|FFC83D|0xFFC83D/i);
    expect(r.files['clip-2.ass']).toContain(`Style: Hook,${HOOK_FONT},`);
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
  it('music: looped from its strong phrase, normalised, faded, ducked under the voice, the mix back to -14 LUFS; a plain fallback', () => {
    const r = buildClipRender({ n: 3, in: 10, out: 40, hook, probe: land, layout: 'split', words: tr.words, music: true });
    const i = r.args.indexOf('{music}');
    expect(r.args.slice(i - 6, i + 1)).toEqual(['{src}', '-stream_loop', '-1', '-ss', '{musicStart}', '-i', '{music}']);
    expect(r.args).toContain('{dir}/clip-3-m.txt');
    const g = r.files['clip-3-m.txt'];
    expect(g).toMatch(/\[1:a\].*loudnorm=I=-18:TP=-6.*afade=t=in:d=0\.5,afade=t=out:st=[\d.]+:d=1\.5.*\[mu\]/);
    expect(g).toContain('[vraw]asplit=2[vo][vkey]');
    expect(g).toMatch(/\[mu\]\[vkey\]sidechaincompress=threshold=[\d.]+:ratio=\d+:attack=\d+:release=\d+/);
    expect(g).toMatch(/\[vo\]\[duck\]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,loudnorm=I=-14:TP=-1\.5:LRA=11/);
    const fadeAt = Number(/afade=t=out:st=([\d.]+)/.exec(g)![1]);
    expect(fadeAt).toBeCloseTo(r.durationS - 1.5, 2);
    expect(r.fallback!.args).not.toContain('{music}');
    expect(r.fallback!.files['clip-3.txt']).not.toContain('[1:a]');
    expect(r.fallback!.files['clip-3.ass']).toBe(r.files['clip-3.ass']);
  });
  it('captions: 2 to 4 words a cue, never across a sentence end; all white, the current word full, the others dimmed', () => {
    const words = sentencesOf(tr.words).slice(0, 3).flatMap((x) => tr.words.slice(x.w0, x.w1 + 1));
    const cues = wordCues(words);
    for (const c of cues) { expect(c.length).toBeLessThanOrEqual(4); expect(c.slice(0, -1).some((w) => /[.?!]$/.test(w.w))).toBe(false); }
    const card = cardLayout(land, 'split', 2);
    const ass = clipAss(hook, words, card, 30);
    expect(ass).toMatch(/Dialogue: 1,0:00:00\.00,.*Hook,,0,0,0,,\{[^}]*\}You don't need money\\Nto buy a business$/m);
    expect(ass).not.toMatch(/\\c&H|3DC8FF/);
    expect(ass).toMatch(new RegExp(`Style: Cap,Inter Display Semi Bold,\\d+,&H73FFFFFF,`));
    const capLines = ass.split('\n').filter((l) => l.includes(',Cap,'));
    expect(capLines.length).toBe(words.length);
    expect(capLines[0]).toMatch(new RegExp(`\\{\\\\an4\\\\pos\\(${card.cap.x},${Math.round(card.cap.y)}\\)\\\\fad\\(120,0\\)\\}\\{\\\\1a&H00&\\}Most\\{\\\\1a${CAP_DIM}\\} people think$`));
  });
});

describe('music (ElevenLabs) and the editor side', () => {
  it('the compose request: instrumental, 90 s, mp3, the key in xi-api-key; prompts name no show, film or artist', () => {
    const r = musicRequest('sk_x', MUSIC_TRACKS[0]);
    expect(r.url).toBe('https://api.elevenlabs.io/v1/music?output_format=mp3_44100_192');
    expect(r.init.method).toBe('POST');
    expect(r.init.headers).toMatchObject({ 'xi-api-key': 'sk_x', 'content-type': 'application/json' });
    expect(JSON.parse(String(r.init.body))).toEqual({ prompt: MUSIC_TRACKS[0].prompt, music_length_ms: 90000, model_id: 'music_v1', force_instrumental: true });
    expect(MUSIC_TRACKS.length).toBe(4);
    for (const t of MUSIC_TRACKS) {
      expect(t.prompt).toMatch(/piano ostinato/i);
      expect(t.prompt).toMatch(/no vocals/i);
      expect(t.prompt).not.toMatch(/succession|zimmer|hans|britell|hbo|interstellar|inception|dark knight/i);
      expect(musicKey(t)).toBe(`studio/music/${t.id}.mp3`);
    }
    expect(new Set(MUSIC_TRACKS.map((t) => /(\d+) BPM/.exec(t.prompt)![1])).size).toBe(4); // varied tempo
    expect(musicError(400, JSON.stringify({ detail: { status: 'bad_prompt', message: 'Names an artist.' } }))).toBe('ElevenLabs music failed (400): Names an artist.');
    expect(musicError(401, '{"detail":"invalid key"}')).toMatch(/refused the key \(401\): invalid key/);
  });
  it('tracks rotate across a video\'s clips, from a place fixed by the video', () => {
    expect(pickTrack([], 'abc', 1)).toBeNull();
    const a = [1, 2, 3].map((n) => pickTrack([4, 2, 1], 'video-a', n));
    expect(new Set(a)).toEqual(new Set([1, 2, 4]));
    expect(pickTrack([4, 2, 1], 'video-a', 1)).toBe(a[0]);
    expect(pickTrack([4, 2, 1], 'video-a', 4)).toBe(a[0]);
  });
  it('the editor finds the first strong phrase in the ebur128 log', async () => {
    const src = (editorSrc as string).slice((editorSrc as string).indexOf('export function musicOnset'), (editorSrc as string).indexOf('const musicCache'));
    const musicOnset = new Function(`${src.replace('export function', 'function')}; return musicOnset;`)() as (log: string) => number;
    const line = (t: number, m: number) => `[Parsed_ebur128_0 @ 0x1] t: ${t}    TARGET:-23 LUFS    M: ${m.toFixed(1)} S:-20.0     I: -20.0 LUFS       LRA:   0.0 LU`;
    const frames: string[] = [];
    for (let t = 0.1; t < 12; t += 0.1) frames.push(line(+t.toFixed(1), +t.toFixed(1) < 5 ? -24 : -15));
    frames.push('  Integrated loudness:', '    I:         -16.0 LUFS');
    expect(musicOnset(frames.join('\n'))).toBeCloseTo(4.6, 1); // the loud part starts at 5.0 s; the 0.4 s window
    expect(musicOnset('')).toBe(0);
    // a quiet blip that does not last is not the phrase
    const blip = frames.map((l) => (/t: 2\.0 /.test(l) ? line(2, -14) : l));
    expect(musicOnset(blip.join('\n'))).toBeCloseTo(4.6, 1);
  });
});

describe('hook swearing', () => {
  it('the quote fallback drops swear words and the checker flags them', async () => {
    const V = await import('../src/studio/viral');
    const h = V.quoteHook("This new thing we're pushing fuck solves the problem.");
    expect(h.text.toLowerCase()).not.toMatch(/fuck/);
    expect(V.hookProblems({ text: 'This shit works' }, 'this shit works')).toContain('No swearing in the hook.');
  });
});
