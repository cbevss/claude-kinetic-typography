// Grapheme-safe splitting with Intl.Segmenter. Mirrors scripts/split_text.py for Latin copy.
export type Word = {text: string; units: string[]};

const BREAKING = /[\t \u1680\u2000-\u2006\u2008-\u200a\u205f\u3000]+/;
// Cursive or reordering scripts: letters in separate boxes lose their shaping.
const SHAPED = /[\u0590-\u109F\u1780-\u18AF\u1A00-\u1CFF\uA800-\uABFF\uFB1D-\uFDFF\uFE70-\uFEFF]/;
const LIGATURE = /ffi|ffl|ff|fi|fl/g;

export const graphemes = (text: string, locale?: string): string[] =>
  Array.from(new Intl.Segmenter(locale, {granularity: 'grapheme'}).segment(text), (s) => s.segment);

export const units = (word: string, keepLigatures = false): string[] => {
  if (SHAPED.test(word)) return [word];
  if (!keepLigatures) return graphemes(word);
  const out: string[] = [];
  let at = 0;
  for (const match of word.matchAll(LIGATURE)) {
    out.push(...graphemes(word.slice(at, match.index)), match[0]);
    at = match.index + match[0].length;
  }
  out.push(...graphemes(word.slice(at)));
  return out;
};

export const splitLines = (text: string, keepLigatures = false): Word[][] =>
  text.split('\n').map((line) =>
    line.split(BREAKING).filter(Boolean).map((word) => ({text: word, units: units(word, keepLigatures)})),
  );
