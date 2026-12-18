import {staticFile} from 'remotion';

// Fonts are bundled in public/fonts and loaded locally. Loading them from Google Fonts made headless renders
// flicker (text invisible while Chromium waited on a font it could not fetch).
const load = (family: string, file: string, weight: string) => {
  if (typeof document === 'undefined' || typeof FontFace === 'undefined') return Promise.resolve();
  const face = new FontFace(family, `url(${staticFile(`fonts/${file}`)}) format('truetype')`, {weight, style: 'normal', display: 'block'});
  return face.load().then((f) => { (document.fonts as unknown as {add: (x: FontFace) => void}).add(f); });
};

export const DISPLAY_FONT = 'Inter Tight';
export const TEXT_FONT = 'Inter';

export const fontsReady = Promise.all([
  load(DISPLAY_FONT, 'InterTight-700.ttf', '700'),
  load(DISPLAY_FONT, 'InterTight-800.ttf', '800'),
  load(DISPLAY_FONT, 'InterTight-900.ttf', '900'),
  load(TEXT_FONT, 'Inter-500.ttf', '500'),
  load(TEXT_FONT, 'Inter-600.ttf', '600'),
  load(TEXT_FONT, 'Inter-700.ttf', '700'),
]);
