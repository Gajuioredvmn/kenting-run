// ===================== the radio: original tracks for a small FM band — slap bass, electric piano, brass, gated drums =====================
// Every song is written here as patterns: 16 steps a bar, notes like 'E5', '.' to rest, '-' to hold.
// A scheduler looks a third of a second ahead and books each note on the audio clock, so a slow frame never drops a beat.
const NOTE = (n) => { const m = /^([A-G])(#|b)?(-?\d)$/.exec(n); if (!m) return null; const k = { C: 0, D: 2, E: 4, F: 5, G: 7, A: 9, B: 11 }[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0); return 440 * Math.pow(2, (k + (+m[3] + 1) * 12 - 69) / 12); };
const bar = (s) => s.trim().split(/\s+/);
// chords as note names; the pad, the stabs and the arpeggio all read them
const CH = {
  Fmaj7: ['F3', 'A3', 'C4', 'E4'], G: ['G3', 'B3', 'D4', 'G4'], Em7: ['E3', 'G3', 'B3', 'D4'], Am7: ['A3', 'C4', 'E4', 'G4'], Dm7: ['D3', 'F3', 'A3', 'C4'],
  Cmaj7: ['C3', 'E3', 'G3', 'B3'], C: ['C3', 'E3', 'G3', 'C4'], Am: ['A3', 'C4', 'E4', 'A4'], F: ['F3', 'A3', 'C4', 'F4'], Gsus: ['G3', 'C4', 'D4', 'G4'], E7: ['E3', 'G#3', 'B3', 'D4'],
  Em9: ['E3', 'G3', 'B3', 'F#4'], A13: ['A3', 'C#4', 'F#4', 'G4'], Bm7: ['B2', 'D3', 'F#3', 'A3'], B7: ['B2', 'D#3', 'F#3', 'A3'], Am9: ['A2', 'C3', 'G3', 'B3'],
  A: ['A3', 'C#4', 'E4', 'A4'], D: ['D3', 'F#3', 'A3', 'D4'], E: ['E3', 'G#3', 'B3', 'E4'], Bm: ['B2', 'D3', 'F#3', 'B3'], Fsm: ['F#3', 'A3', 'C#4', 'F#4'],
  Dmaj7: ['D3', 'F#3', 'A3', 'C#4'], Gmaj7: ['G3', 'B3', 'D4', 'F#4'], A7: ['A3', 'C#4', 'E4', 'G4'], Fsm7: ['F#3', 'A3', 'C#4', 'E4'],
  Bb: ['Bb3', 'D4', 'F4', 'Bb4'], Eb: ['Eb3', 'G3', 'Bb3', 'Eb4'], Gm7: ['G3', 'Bb3', 'D4', 'F4'], Cm7: ['C3', 'Eb3', 'G3', 'Bb3'], Fsus: ['F3', 'Bb3', 'C4', 'F4'], F7: ['F3', 'A3', 'C4', 'Eb4'], D7: ['D3', 'F#3', 'A3', 'C4'], Dm: ['D3', 'F3', 'A3', 'D4'], Em: ['E3', 'G3', 'B3', 'E4'],
};
const REST8 = Array(8).fill('. . . . . . . . . . . . . . . .');
const SONGS = [
  {
    id: 'breeze', name: '南國之風', en: 'SOUTHERN BREEZE', bpm: 126, swing: 0, lead: 'brass', order: [0, 1, 2, 0, 1, 3],
    drums: { k: 'x...x..x..x.x...', s: '....x.......x...', h: 'x.x.x.x.x.x.x.xx', o: '..............x.', c: '....x.......x...' },
    parts: [
      { ch: ['Fmaj7', 'G', 'Em7', 'Am7', 'Dm7', 'G', 'Cmaj7', 'C'], bass: 'R.Ro.R.oR.Ro.R.o',
        lead: ['E5 . . G5 . A5 . C6 . . A5 . G5 . E5 .', 'D5 . . E5 . G5 . B5 . . A5 . G5 - - .', 'G5 . . B5 . A5 . G5 . E5 . D5 . E5 - .', 'C5 - - - . . E5 . . A5 . . G5 - - .',
          'F5 . . A5 . C6 . D6 . . C6 . A5 . F5 .', 'G5 - - . B5 . . D6 . . C6 . B5 - - .', 'C6 - - . B5 . G5 . E5 . . G5 - - . .', 'C6 - - - - - - - . . . . G5 . A5 .'] },
      { ch: ['Am', 'F', 'G', 'C', 'Am', 'F', 'Gsus', 'G'], bass: 'R..R..R.R..R.oR.',
        lead: ['A5 - - . G5 . E5 . . C5 . E5 . A5 . .', 'C6 - - . A5 . F5 . . A5 . C6 . F6 . .', 'D6 - - . B5 . G5 . . D5 . G5 . B5 . .', 'E6 - - - . . C6 . . G5 . E5 . G5 . .',
          'A5 - - . C6 . E6 . . D6 . C6 . A5 . .', 'F5 - - . A5 . C6 . . F6 . E6 . C6 . .', 'D6 - - - . C6 . D6 . . G6 - - - . .', 'F6 - E6 - D6 - B5 - G5 - . . . . . .'] },
      { ch: ['Fmaj7', 'Fmaj7', 'Em7', 'Am7', 'Dm7', 'Em7', 'Fmaj7', 'Gsus'], bass: 'R.....R.R...o...', lead2: 'ep', thin: true,
        lead: ['. . A5 . C6 . E6 . . . D6 . C6 - - .', '. . A5 . G5 . A5 . . . C6 - - - . .', '. . G5 . B5 . D6 . . . C6 . B5 - - .', '. . C6 . B5 . G5 . E5 - - - . . . .',
          '. . F5 . A5 . C6 . . . E6 . D6 - - .', '. . B5 . D6 . E6 . . . G6 - - - . .', 'A6 - - . G6 . E6 . . C6 . D6 . E6 . .', 'D6 - - - - - - - G5 . A5 . B5 . D6 .'] },
      { ch: ['Fmaj7', 'G', 'Em7', 'Am7', 'Dm7', 'Gsus', 'C', 'C'], bass: 'R.oR.RoRR.oR.RoR', lead2: 'gtr',
        lead: ['C6 D6 E6 - . E6 . D6 C6 . A5 . C6 - - .', 'B5 C6 D6 - . D6 . B5 G5 . A5 . B5 - - .', 'G6 - E6 . D6 . B5 . G5 . B5 . D6 . E6 .', 'E6 - - - C6 - A5 - G5 . A5 . C6 . E6 .',
          'F6 - - . E6 . D6 . A5 . D6 . F6 - - .', 'G6 - - - F6 - D6 - C6 . D6 . F6 . G6 .', 'E6 - - - - - - - G5 . C6 . E6 . G6 .', 'C7 - - - - - - - . . . . . . . .'] },
    ],
  },
  {
    id: 'harbor', name: '港都夜曲', en: 'HARBOR FUNK', bpm: 108, swing: 0.12, lead: 'sax', order: [0, 0, 1, 0, 2],
    drums: { k: 'x..x..x...x..x..', s: '....x.......x..x', h: 'xxxxxxxxxxxxxxxx', o: '......x.......x.', c: '....x.......x...' },
    parts: [
      { ch: ['Em9', 'A13', 'Em9', 'A13', 'Cmaj7', 'Bm7', 'Am9', 'B7'], bass: 'R.oR..R.R.o..R.o',
        lead: ['B4 . E5 . G5 . . F#5 . E5 . D5 . . E5 .', '. . . . C#5 . E5 . F#5 . . E5 - - . .', 'B4 . E5 . G5 . . A5 . B5 . A5 . G5 . .', 'F#5 - - . E5 . . C#5 . . E5 - - - . .',
          'G5 . . E5 . G5 . B5 . . A5 . G5 . E5 .', 'F#5 - - . D5 . F#5 . A5 . . F#5 - - . .', 'E5 . . C5 . E5 . G5 . . B5 . A5 . G5 .', 'F#5 - - - D#5 - - - B4 - - - . . . .'] },
      { ch: ['Cmaj7', 'D', 'Bm7', 'Em7', 'Cmaj7', 'D', 'Em9', 'B7'], bass: 'R..R.oR.R..R.oRo', lead2: 'ep',
        lead: ['. . G5 . B5 - - . A5 . G5 . E5 . . .', '. . A5 . D6 - - . C#6 . A5 . F#5 . . .', '. . F#5 . A5 - - . G5 . F#5 . D5 . . .', 'E5 - - - - - . . B4 . D5 . E5 . G5 .',
          '. . G5 . E6 - - . D6 . B5 . G5 . . .', '. . A5 . F#6 - - . E6 . D6 . A5 . . .', 'B5 - - - - - - - G5 . A5 . B5 . D6 .', 'D#6 - - - B5 - - - A5 - F#5 - D#5 - B4 -'] },
      { ch: ['Em9', 'A13', 'Em9', 'A13', 'Em9', 'A13', 'Am9', 'B7'], bass: 'R.oRR.oRR.oRR.oR', lead2: 'brass',
        lead: ['E5 E5 . E5 . . G5 . . . . . . . . .', 'F#5 F#5 . E5 . . C#5 . . . . . . . . .', 'E5 E5 . E5 . . B5 . . . A5 . G5 . . .', 'F#5 - - - - - - . . . . . . . . .',
          'E5 E5 . E5 . . G5 . . . . . . . . .', 'F#5 F#5 . A5 . . C#6 . . . . . . . . .', 'C6 - - B5 - - A5 - G5 - - E5 - - G5 -', 'F#5 - - - - - - - A5 - - - B5 - - -'] },
    ],
  },
  {
    id: 'mango', name: '芒果公路', en: 'MANGO HIGHWAY', bpm: 150, swing: 0, lead: 'gtr', order: [0, 1, 0, 1, 2], power: true,
    drums: { k: 'x...x...x...x.x.', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', o: '', c: '' },
    parts: [
      { ch: ['A', 'G', 'D', 'A', 'A', 'G', 'D', 'E'], bass: 'RRRRRRRRRRRRRRRR',
        lead: ['A5 - - - E5 - A5 - C#6 - - - B5 - A5 -', 'B5 - - - D5 - G5 - B5 - - - A5 - G5 -', 'F#5 - - - A5 - D6 - F#6 - - - E6 - D6 -', 'C#6 - - - - - - - . . . . E5 . A5 .',
          'A5 - - - E5 - A5 - C#6 - - - E6 - C#6 -', 'D6 - - - B5 - G5 - B5 - - - D6 - B5 -', 'A5 - - - F#5 - A5 - D6 - - - C#6 - A5 -', 'B5 - - - - - - - G#5 - - - E5 - - -'] },
      { ch: ['Fsm', 'D', 'A', 'E', 'Fsm', 'D', 'E', 'E'], bass: 'R.R.R.R.R.R.R.RR',
        lead: ['F#5 - - - C#6 - - - A5 - F#5 - E5 - F#5 -', 'D5 - - - F#5 - - - A5 - D6 - C#6 - A5 -', 'E5 - - - A5 - - - C#6 - E6 - C#6 - A5 -', 'B5 - - - - - - - G#5 - - - E5 - - -',
          'F#5 - A5 - C#6 - F#6 - E6 - C#6 - A5 - F#5 -', 'D6 - - - A5 - F#5 - A5 - D6 - F#6 - D6 -', 'E6 - - - - - B5 - G#5 - - - E5 - B4 -', 'E5 - - - - - - - . . . . . . . .'] },
      { ch: ['D', 'E', 'Fsm', 'A', 'D', 'E', 'A', 'E'], bass: 'R.RRR.RRR.RRR.RR',
        lead: ['F#6 E6 D6 A5 F#6 E6 D6 A5 F#6 E6 D6 A5 F#6 - - -', 'G#6 F#6 E6 B5 G#6 F#6 E6 B5 G#6 F#6 E6 B5 G#6 - - -', 'A6 - F#6 - C#6 - A5 - C#6 - F#6 - A6 - - -', 'E6 - C#6 - A5 - E5 - A5 - C#6 - E6 - - -',
          'D6 - - F#6 - - A6 - F#6 - - D6 - - A5 -', 'E6 - - G#6 - - B6 - G#6 - - E6 - - B5 -', 'C#6 - - - E6 - - - A6 - - - - - - -', 'G#6 - - - E6 - - - B5 - D6 - E6 - G#6 -'] },
    ],
  },
  {
    id: 'light', name: '燈塔', en: 'LIGHTHOUSE', bpm: 88, swing: 0.08, lead: 'flute', order: [0, 1, 0, 1],
    drums: { k: 'x.......x..x....', s: '....x.......x...', h: '..x...x...x...x.', o: '', c: '' },
    parts: [
      { ch: ['Dmaj7', 'Bm7', 'Gmaj7', 'A7', 'Dmaj7', 'Fsm7', 'Gmaj7', 'A7'], bass: 'R.....R.R..o....',
        lead: ['F#5 - - - E5 - D5 - . . A4 - - - . .', 'B4 - - - D5 - F#5 - E5 - - - . . . .', 'D5 - - - B4 - D5 - G5 - - - F#5 - E5 -', 'E5 - - - - - - - C#5 - - - . . . .',
          'F#5 - - - A5 - - - F#5 - E5 - D5 - . .', 'C#5 - - - E5 - - - A5 - - - G#5 - . .', 'B4 - - - D5 - G5 - F#5 - - - E5 - D5 -', 'E5 - - - - - - - - - - - . . . .'] },
      { ch: ['Gmaj7', 'A7', 'Fsm7', 'Bm7', 'Gmaj7', 'A7', 'Dmaj7', 'Dmaj7'], bass: 'R.....R.R..o....', lead2: 'ep',
        lead: ['B5 - - - A5 - G5 - . . F#5 - - - . .', 'A5 - - - G5 - E5 - . . C#5 - - - . .', 'F#5 - - - A5 - C#6 - . . B5 - A5 - . .', 'D6 - - - - - C#6 - B5 - - - . . . .',
          'B5 - - - D6 - - - G5 - - - A5 - B5 -', 'C#6 - - - A5 - - - E5 - - - G5 - A5 -', 'F#5 - - - - - - - - - - - . . . .', '. . D5 - F#5 - A5 - D6 - - - . . . .'] },
    ],
  },
  {
    id: 'nightrun', name: '夜衝', en: 'NIGHT RUN', bpm: 118, swing: 0, lead: 'saw', order: [0, 1, 0, 2, 1], arp16: true,
    drums: { k: 'x...x...x...x...', s: '....x.......x...', h: '..x...x...x...x.', o: '', c: '............x...' },
    parts: [
      { ch: ['Am', 'Am', 'F', 'G', 'Am', 'Am', 'F', 'E7'], bass: 'RRoRRRoRRRoRRRoR',
        lead: ['A4 - - - - - C5 - E5 - - - D5 - C5 -', 'E5 - - - - - - - . . . . . . . .', 'F5 - - - - - E5 - C5 - - - A4 - C5 -', 'D5 - - - - - - - B4 - - - G4 - - -',
          'A4 - - - - - C5 - E5 - - - A5 - G5 -', 'E5 - - - - - - - . . . . C5 - D5 -', 'F5 - - - A5 - - - G5 - F5 - E5 - C5 -', 'E5 - - - - - - - G#5 - - - B5 - - -'] },
      { ch: ['F', 'G', 'Am', 'C', 'F', 'G', 'Am', 'Am'], bass: 'RRoRRRoRRRoRRRoR', lead2: 'brass',
        lead: ['C6 - - A5 - - F5 - C6 - - A5 - - F5 -', 'B5 - - G5 - - D5 - B5 - - G5 - - D5 -', 'C6 - - B5 - - A5 - E6 - - - - - - -', 'E6 - - D6 - - C6 - G5 - - - - - - -',
          'F6 - - E6 - - C6 - A5 - - C6 - - F6 -', 'G6 - - D6 - - B5 - G5 - - B5 - - D6 -', 'E6 - - - - - - - - - - - . . . .', '. . . . E5 - G5 - A5 - C6 - D6 - E6 -'] },
      { ch: ['Dm7', 'Dm7', 'Am7', 'Am7', 'Fmaj7', 'Fmaj7', 'Gsus', 'E7'], bass: 'R.......R.......', lead2: 'ep', thin: true,
        lead: ['. . . . A5 - - - F5 - - - D5 - - -', '. . . . . . . . . . . . . . . .', '. . . . G5 - - - E5 - - - C5 - - -', '. . . . . . . . . . . . . . . .', '. . . . E6 - - - C6 - - - A5 - - -', '. . . . . . . . A5 - B5 - C6 - - -', 'D6 - - - - - - - G5 - - - - - - -', 'E5 F5 G#5 B5 E5 F5 G#5 B5 D6 - - - B5 - G#5 -'] },
    ],
  },
  {
    id: 'title', hide: true, name: '出發', en: 'FORMOSA RUN', bpm: 132, swing: 0, lead: 'brass', order: [0, 1, 2, 1],
    drums: { k: 'x..x..x.x..x..x.', s: '....x.......x...', h: 'x.x.x.x.x.x.x.x.', o: '..............x.', c: '....x.......x..x' },
    parts: [
      { ch: ['Bb', 'F', 'Gm7', 'Eb', 'Bb', 'F', 'Eb', 'Fsus'], bass: 'R..R..R.R..R..o.',
        lead: ['F5 - - Bb5 - - D6 - - - C6 - Bb5 - C6 -', 'A5 - - F5 - - C6 - - - Bb5 - A5 - F5 -', 'G5 - - Bb5 - - D6 - - - F6 - D6 - Bb5 -', 'G5 - - - - - Bb5 - Eb6 - - - D6 - Bb5 -',
          'F5 - - Bb5 - - D6 - - - F6 - D6 - Bb5 -', 'C6 - - A5 - - F5 - - - A5 - C6 - F6 -', 'Eb6 - - D6 - - Bb5 - G5 - - - Bb5 - D6 -', 'C6 - - - - - - - . . F5 . A5 . C6 .'] },
      { ch: ['Eb', 'F', 'Dm7', 'Gm7', 'Eb', 'F', 'Bb', 'Bb'], bass: 'R.Ro.R.oR.Ro.R.o',
        lead: ['G5 . Bb5 . Eb6 - - D6 - - Bb5 - G5 - - .', 'A5 . C6 . F6 - - Eb6 - - C6 - A5 - - .', 'F5 . A5 . D6 - - C6 - - A5 - F5 - - .', 'Bb5 - - - D6 - - - G6 - - - F6 - D6 -',
          'Eb6 - - D6 - - Eb6 - G6 - - F6 - - Eb6 -', 'F6 - - Eb6 - - F6 - A6 - - G6 - - F6 -', 'D6 - - - - - - - Bb5 - D6 - F6 - Bb6 -', 'Bb6 - - - - - - - . . . . . . . .'] },
      { ch: ['Gm7', 'Eb', 'Bb', 'F', 'Gm7', 'Eb', 'Cm7', 'F7'], bass: 'R.....R.R...R...', lead2: 'flute', thin: true,
        lead: ['D6 - - - - - C6 - Bb5 - - - G5 - - -', 'Bb5 - - - - - - - G5 - Bb5 - C6 - - -', 'D6 - - - - - F6 - D6 - - - Bb5 - - -', 'C6 - - - - - - - - - - - . . . .', 'D6 - - - - - C6 - Bb5 - - - G5 - - -', 'Eb6 - - - - - D6 - Bb5 - - - G5 - Bb5 -', 'C6 - - - Eb6 - - - G6 - - - Eb6 - C6 -', 'F6 - - - - - - - A5 . C6 . Eb6 . F6 .'] },
    ],
  },
  {
    id: 'home', hide: true, name: '到了', en: 'JOURNEY\'S END', bpm: 76, swing: 0, lead: 'ep', order: [0, 1],
    drums: { k: 'x.........x.....', s: '........x.......', h: '..x...x...x...x.', o: '', c: '' },
    parts: [
      { ch: ['G', 'D', 'Em7', 'C', 'G', 'D', 'C', 'D7'], bass: 'R.......R.......', thin: true,
        lead: ['B4 - - - D5 - G5 - F#5 - - - D5 - - -', 'A4 - - - D5 - F#5 - E5 - D5 - . . . .', 'G4 - - - B4 - E5 - D5 - - - B4 - - -', 'C5 - - - E5 - G5 - E5 - D5 - C5 - . .',
          'B4 - - - D5 - G5 - A5 - - - B5 - - -', 'A5 - - - F#5 - D5 - . . D5 - E5 - F#5 -', 'G5 - - - E5 - C5 - D5 - - - E5 - G5 -', 'A5 - - - - - - - F#5 - - - D5 - - -'] },
      { ch: ['C', 'D', 'Bm7', 'Em7', 'C', 'D', 'G', 'G'], bass: 'R.....R.R.....o.', lead2: 'flute',
        lead: ['E5 - - - G5 - C6 - B5 - - - G5 - - -', 'F#5 - - - A5 - D6 - C6 - B5 - A5 - . .', 'B5 - - - F#5 - - - D5 - F#5 - A5 - B5 -', 'G5 - - - - - - - E5 - G5 - B5 - - -',
          'C6 - - - B5 - G5 - E5 - - - G5 - - -', 'A5 - - - D6 - - - F#5 - - - A5 - - -', 'G5 - - - - - - - D5 - G5 - B5 - D6 -', 'G6 - - - - - - - - - - - . . . .'] },
    ],
  },
];
const SONG_TITLE = 5, SONG_END = 6, SONG_NIGHT = 4;
const MUS = { song: null, step: 0, next: 0, timer: null, bus: null, delay: null, on: false, sel: 0 };
function musicBus() {
  if (MUS.bus || !AU.ctx) return; const c = AU.ctx;
  // everything but the kick ducks a hair under each kick; a small bright room; a dotted-eighth echo on the tune
  MUS.out = c.createGain(); MUS.out.gain.value = 0.62; MUS.out.connect(AU.music); MUS.bus = c.createGain(); MUS.bus.connect(MUS.out); MUS.drum = c.createGain(); MUS.drum.gain.value = 0.95; MUS.drum.connect(MUS.out);
  const n = Math.floor(c.sampleRate * 1.1), ir = c.createBuffer(2, n, c.sampleRate); for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); let lp = 0; for (let i = 0; i < n; i++) { const u = i / n; lp += ((Math.random() * 2 - 1) - lp) * (0.75 - 0.5 * u); d[i] = lp * Math.pow(1 - u, 2.6) * (i < 700 ? i / 700 : 1); } }
  MUS.rev = c.createConvolver(); MUS.rev.buffer = ir; const rg = c.createGain(); rg.gain.value = 0.5; MUS.send = c.createGain(); MUS.send.gain.value = 0.35; MUS.send.connect(MUS.rev); MUS.rev.connect(rg); rg.connect(MUS.out);
  // a short burst of the same room, cut off dead: the snare of the age
  MUS.gate = c.createGain(); MUS.gate.gain.value = 0; MUS.gate.connect(MUS.drum); MUS.gsend = c.createGain(); MUS.gsend.gain.value = 1.6; const r2 = c.createConvolver(); r2.buffer = ir; MUS.gsend.connect(r2); r2.connect(MUS.gate);
  MUS.delay = c.createDelay(1); MUS.fb = c.createGain(); MUS.fb.gain.value = 0.30; MUS.dl = c.createGain(); MUS.dl.gain.value = 0.24; const df = c.createBiquadFilter(); df.type = 'lowpass'; df.frequency.value = 3200;
  MUS.delay.connect(df); df.connect(MUS.fb); MUS.fb.connect(MUS.delay); df.connect(MUS.dl); MUS.dl.connect(MUS.bus);
  MUS.shape = distCurve(18); if (MUS.hq) { MUS.pl = c.createStereoPanner(); MUS.pl.pan.value = -0.55; MUS.pl.connect(MUS.drum); MUS.pr = c.createStereoPanner(); MUS.pr.pan.value = 0.5; MUS.pr.connect(MUS.drum); }
}
// The band has been recorded (tools/song.py plays every song through these same instruments, with the full section, and
// keeps the tape): the phone only plays the loop.  If the tape cannot be fetched, the band plays live.
const TAPE = {};
function musicPlay(i) {
  if (!AU.ctx) return; const S = SONGS[((i | 0) + SONGS.length) % SONGS.length]; if (MUS.on && MUS.song === S) return; musicStop(); MUS.song = S; MUS.on = true; const L = songLen(S);
  const go = (b) => { if (MUS.song !== S || !MUS.on) return; const c = AU.ctx, s = c.createBufferSource(), g = c.createGain(); s.buffer = b; s.loop = true; s.loopStart = 0.5; s.loopEnd = 0.5 + L; g.gain.setValueAtTime(0.0001, c.currentTime); g.gain.exponentialRampToValueAtTime(1, c.currentTime + 0.12); s.connect(g); g.connect(AU.music); s.start(c.currentTime + 0.02, 1.0); MUS.tape = { s, g }; };
  if (TAPE[S.id]) return go(TAPE[S.id]);
  fetch(ASSET.base + 'm_' + S.id + '.mp3' + ASSET.v).then((r) => { if (!r.ok) throw 0; return r.arrayBuffer(); }).then((a) => new Promise((res, rej) => AU.ctx.decodeAudioData(a, res, rej))).then((b) => { for (const k in TAPE) if (k !== 'title') delete TAPE[k]; TAPE[S.id] = b; go(b); }).catch(() => { if (MUS.song === S && MUS.on && !MUS.tape) musicLive(S); });
}
const songLen = (S) => (S.order || S.parts).length * 128 * 60 / S.bpm / 4;
function musicLive(S) {
  musicBus(); MUS.step = 0; MUS.next = AU.ctx.currentTime + 0.12; MUS.on = true;
  MUS.bus.gain.cancelScheduledValues(0); MUS.bus.gain.setValueAtTime(1, AU.ctx.currentTime); MUS.delay.delayTime.value = Math.min(0.95, (60 / S.bpm) * 0.75); MUS.timer = setInterval(musicTick, 40);
}
function musicStop() { if (MUS.tape) { const { s, g } = MUS.tape, t = AU.ctx.currentTime; g.gain.setTargetAtTime(0.0001, t, 0.08); s.stop(t + 0.5); MUS.tape = null; } if (MUS.timer) clearInterval(MUS.timer); MUS.timer = null; MUS.on = false; }
function musicTick() {
  const c = AU.ctx, S = MUS.song; if (!c || !S || c.state !== 'running') return; const st = 60 / S.bpm / 4; if (MUS.next < c.currentTime - 0.5) MUS.next = c.currentTime + 0.05;
  while (MUS.next < c.currentTime + 0.34) { musicStep(S, MUS.step, MUS.next, st); MUS.next += st * (MUS.step % 2 ? 1 - S.swing : 1 + S.swing); MUS.step++; }
}
const _bars = new Map(), barOf = (s) => { let b = _bars.get(s); if (!b) _bars.set(s, (b = bar(s))); return b; };
function musicStep(S, step, t, st) {
  const perPart = 8 * 16, ord = S.order || S.parts.map((_, i) => i), k = step % (perPart * ord.length), part = S.parts[ord[Math.floor(k / perPart)]], b = Math.floor((k % perPart) / 16), i = k % 16, first = step >= 16;
  const D = S.drums, ch = CH[part.ch[b]], thin = part.thin, slow = S.bpm < 95, last = b === 7;
  if (D.k[i] === 'x' && !(thin && i % 8)) mKick(t); if (D.s[i] === 'x' && !(thin && b < 4)) mSnare(t, slow ? 0.7 : 1); if (D.h[i] === 'x' && !(thin && i % 4 !== 2)) mHat(t, 0.035, i % 4 === 2 ? 0.05 : 0.032); if (D.o && D.o[i] === 'x' && !thin) mHat(t, 0.16, 0.05); if (D.c && D.c[i] === 'x' && !thin) mClap(t);
  if (i === 0 && b === 0 && first && !slow) mCrash(t); if (i === 0 && b === 4 && !thin && !slow) mCrash(t, 0.4);
  if (last && !slow && i >= 8 && i % 2 === 0) mTom(t, [190, 160, 130, 100][(i - 8) >> 1]); if (last && i >= 12 && !slow && i % 2) mSnare(t, 0.5);
  // bass: R root, o octave up; slapped
  const bs = part.bass[i]; if (bs === 'R' || bs === 'o') { let len = 1; while (i + len < 16 && part.bass[i + len] === '.') len++; mBass(NOTE(ch[0].replace(/\d/, (d) => String(+d - 1))) * (bs === 'o' ? 2 : 1), t, st * Math.min(len, 3) * 0.92, bs === 'o', S.id); }
  // chords: a pad held through the bar, stabs on the off-beats, power chords for the rock one
  if (i === 0) for (const n of ch) mPad(NOTE(n), t, st * 15.5, thin ? 0.05 : S.power ? 0.012 : 0.032);
  if (S.power) { if (i % 8 === 0 || i === 6 || i === 14) mPower(NOTE(ch[0]), t, st * (i % 8 === 0 ? 5 : 1.6)); }
  else if ((S.id === 'harbor' && (i === 2 || i === 6 || i === 11)) || (S.id === 'breeze' && (i === 6 || i === 14 || i === 3)) || (S.id === 'title' && (i === 3 || i === 6 || i === 11 || i === 14))) for (const n of ch) mEP(NOTE(n) * 2, t, st * 1.2, 0.05);
  else if (slow && (i === 0 || i === 6 || i === 10)) ch.forEach((n, j) => mEP(NOTE(n) * 1, t + j * 0.018, st * 5, 0.05));
  // arpeggio
  if (S.arp16) mPluck(NOTE(ch[[0, 2, 1, 3][i % 4]]) * (i % 8 < 4 ? 2 : 4), t, st * 0.9, 0.05); else if (!S.power && !slow && i % 2 === 0) mPluck(NOTE(ch[(i / 2) % ch.length]) * 4, t, st * 1.4, 0.022);
  // the full section, for the tape: shaker, congas, a ride, and a second voice under the tune
  if (MUS.hq) {
    if (!S.power && !thin) { noiseHit(t, 'bandpass', 6800, 1.4, (i % 4 === 0 ? 0.05 : i % 2 ? 0.018 : 0.03), 0.045, MUS.pr); }
    if ((S.id === 'breeze' || S.id === 'harbor') && !thin) { const cg = { 3: 1, 6: 0, 7: 0, 11: 1, 14: 0, 15: 0 }[i]; if (cg != null) { tone(t, 'sine', cg ? 260 : 350, cg ? 205 : 300, 0.16, 0.16, MUS.pl); noiseHit(t, 'bandpass', 1300, 1.5, 0.05, 0.02, MUS.pl); } }
    if (S.id === 'title' && i % 4 === 2) noiseHit(t, 'bandpass', 9800, 3, 0.07, 0.09, MUS.pl); if (S.id === 'mango' && i % 4 === 0) noiseHit(t, 'bandpass', 5600, 2.4, 0.06, 0.32, MUS.pr);
    if (S.id === 'title' || S.id === 'home' || S.id === 'light') { if (i === 0) for (const n of ch.slice(1)) mString(NOTE(n) * 4, t, st * 15.8, thin ? 0.016 : 0.011); }
  }
  // the tune: a note and how long it is held
  const L = barOf(part.lead[b]), n = L[i]; if (n && n !== '.' && n !== '-') { let len = 1; while (L[i + len] === '-') len++; mLead(NOTE(n), t, st * len * 0.95, part.lead2 || S.lead); if (MUS.hq && S.id !== 'home' && (b >= 4 || thin || S.id === 'title')) { const f = NOTE(n); let h = 0; for (const c of ch) for (let o = 0.5; o < 9; o *= 2) { const q = NOTE(c) * o; if (q < f * 0.86 && q > h) h = q; } if (h) { MUS.lv = 0.42; mLead(h, t + 0.006, st * len * 0.93, part.lead2 || S.lead); MUS.lv = 1; } } }
}
// ---------- instruments ----------
function mEnv(g, t, a, peak, d, sus) { g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + a); g.gain.setTargetAtTime(sus == null ? 0.0001 : peak * sus, t + a, d / 3); }
function mPan(node, p, dest) { if (!MUS.hq || !p) { node.connect(dest); return; } const q = AU.ctx.createStereoPanner(); q.pan.value = p; node.connect(q); q.connect(dest); }
function mGain(dest, send, pan) { const g = AU.ctx.createGain(); mPan(g, pan, dest || MUS.bus); if (send) { const s = AU.ctx.createGain(); s.gain.value = send; g.connect(s); s.connect(MUS.send); } return g; }
// two-operator FM: a sine bent by a sine whose depth falls away
function mFM(dest, f, ratio, i0, i1, tau, t, end) { const c = AU.ctx, o = c.createOscillator(), m = c.createOscillator(), mg = c.createGain(); o.frequency.value = f; m.frequency.value = f * ratio; mg.gain.setValueAtTime(f * ratio * i0, t); mg.gain.setTargetAtTime(f * ratio * i1, t, tau); m.connect(mg); mg.connect(o.frequency); o.connect(dest); o.start(t); m.start(t); o.stop(end); m.stop(end); return o; }
function mKick(t) { const c = AU.ctx, o = c.createOscillator(), g = c.createGain(); o.frequency.setValueAtTime(190, t); o.frequency.exponentialRampToValueAtTime(46, t + 0.09); o.connect(g); g.connect(MUS.drum); g.gain.setValueAtTime(0.95, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.28); o.start(t); o.stop(t + 0.3); noiseHit(t, 'highpass', 2400, 0.7, 0.12, 0.012, MUS.drum); const d = MUS.bus.gain; d.setValueAtTime(0.72, t); d.linearRampToValueAtTime(1, t + 0.13); }
function mSnare(t, k) { k = k || 1; const c = AU.ctx, g = c.createGain(); g.gain.value = 1; g.connect(MUS.drum); g.connect(MUS.gsend); noiseHit(t, 'bandpass', 2300, 0.6, 0.42 * k, 0.13, g); noiseHit(t, 'highpass', 5200, 0.7, 0.16 * k, 0.09, g); tone(t, 'triangle', 240, 165, 0.30 * k, 0.09, g); const G2 = MUS.gate.gain; G2.setValueAtTime(0.55 * k, t); G2.setValueAtTime(0.5 * k, t + 0.13); G2.linearRampToValueAtTime(0, t + 0.17); }
function mClap(t) { for (const d of [0, 0.011, 0.024]) noiseHit(t + d, 'bandpass', 1500, 1.4, 0.11, d ? 0.07 : 0.02, MUS.drum); }
function mTom(t, f) { tone(t, 'sine', f * 1.6, f, 0.42, 0.2, MUS.drum); noiseHit(t, 'lowpass', 900, 1, 0.08, 0.04, MUS.drum); }
function mCrash(t, k) { noiseHit(t, 'highpass', 5600, 0.4, 0.16 * (k || 1), 1.1, MUS.drum); noiseHit(t, 'bandpass', 8200, 2, 0.08 * (k || 1), 0.7, MUS.drum); }
function mHat(t, dur, v) { noiseHit(t, 'highpass', 8200, 0.8, v * 3, dur, MUS.drum); }
function mBass(f, t, dur, pop, id) {
  const g = mGain(), end = t + dur + 0.12; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(pop ? 0.30 : 0.36, t + 0.004); g.gain.setTargetAtTime(0.20, t + 0.02, 0.09); g.gain.setTargetAtTime(0.0001, t + dur, 0.018);
  mFM(g, f, 1, pop ? 5 : 3.4, 0.9, 0.05, t, end); if (id === 'nightrun' || id === 'mango') { const c = AU.ctx, o = c.createOscillator(), fl = c.createBiquadFilter(), q = c.createGain(); o.type = 'sawtooth'; o.frequency.value = f; fl.type = 'lowpass'; fl.frequency.setValueAtTime(1500, t); fl.frequency.exponentialRampToValueAtTime(260, t + 0.12); fl.Q.value = 5; q.gain.value = 0.7; o.connect(fl); fl.connect(q); q.connect(g); o.start(t); o.stop(end); }
  if (pop) noiseHit(t, 'bandpass', 2800, 2.5, 0.05, 0.02, MUS.bus);
}
function mPad(f, t, dur, v) {
  const c = AU.ctx, fl = c.createBiquadFilter(), g = mGain(null, 0.7); fl.type = 'lowpass'; fl.frequency.setValueAtTime(700, t); fl.frequency.linearRampToValueAtTime(1500, t + dur * 0.6); fl.connect(g);
  for (const d of MUS.hq ? [0.992, 0.997, 1.004, 1.009] : [0.995, 1.005]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * d; mPan(o, d < 1 ? -0.7 : 0.7, fl); o.start(t); o.stop(t + dur + 0.3); }
  g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.14); g.gain.setValueAtTime(v, t + dur - 0.1); g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.25);
}
function mString(f, t, dur, v) { const c = AU.ctx, g = mGain(null, 0.9), fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = 3800; fl.connect(g); for (const d of [0.994, 1, 1.007]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * d; mPan(o, (d - 1) * 100, fl); o.start(t); o.stop(t + dur + 0.6); } g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.35); g.gain.setValueAtTime(v, t + dur - 0.1); g.gain.linearRampToValueAtTime(0.0001, t + dur + 0.5); }
function mEP(f, t, dur, v) { const g = mGain(null, 0.5, -0.35), end = t + dur + 0.35; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + 0.004); g.gain.setTargetAtTime(v * 0.35, t + 0.01, 0.22); g.gain.setTargetAtTime(0.0001, t + dur, 0.07); mFM(g, f, 1, 1.5, 0.35, 0.18, t, end); const q = AU.ctx.createGain(); q.gain.value = 0.22; q.connect(g); mFM(q, f, 14, 0.12, 0, 0.05, t, Math.min(end, t + 0.4)); }
function mPluck(f, t, dur, v) { MUS.side = -(MUS.side || 1); const g = mGain(null, 0.6, 0.55 * MUS.side); mEnv(g, t, 0.002, v, dur); mFM(g, f, 2, 1.8, 0.1, 0.04, t, t + dur + 0.12); }
function mPower(f, t, dur) { if (MUS.hq) { mPower1(f * 0.997, t, dur, -0.8); mPower1(f * 1.003, t + 0.008, dur, 0.8); } else mPower1(f, t, dur, 0); }
function mPower1(f, t, dur, pan) { const c = AU.ctx, sh = c.createWaveShaper(), fl = c.createBiquadFilter(), g = mGain(null, 0.2, pan), pre = c.createGain(); while (f > 200) f /= 2; pre.gain.value = 0.35; sh.curve = MUS.shape; fl.type = 'lowpass'; fl.frequency.value = 2600; pre.connect(sh); sh.connect(fl); fl.connect(g); for (const m of [1, 1.4983, 2]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * m; o.connect(pre); o.start(t); o.stop(t + dur + 0.1); } g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(MUS.hq ? 0.06 : 0.085, t + 0.006); g.gain.setTargetAtTime(MUS.hq ? 0.045 : 0.06, t + 0.05, 0.1); g.gain.setTargetAtTime(0.0001, t + dur, 0.025); }
function mLead(f, t, dur, type) {
  const c = AU.ctx, g = mGain(null, 0.45, MUS.lv < 1 ? 0.4 : -0.08), end = t + dur + 0.14, lv = MUS.lv || 1, vib = (o, dep) => { if (dur < 0.18) return; const l = c.createOscillator(), a = c.createGain(); l.frequency.value = 5.6; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(f * dep, t + Math.min(dur, 0.35)); l.connect(a); a.connect(o.frequency); l.start(t); l.stop(end); }; g.connect(MUS.delay);
  const shape = (v, a, s, tau) => { v *= lv; g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.setTargetAtTime(v * s, t + a, tau); g.gain.setTargetAtTime(0.0001, t + dur, 0.022); };
  if (type === 'brass') { shape(0.17, 0.022, 0.72, 0.12); vib(mFM(g, f, 1, 0.6, 1.5, 0.03, t, end), 0.006); const q = c.createGain(); q.gain.value = 0.5; q.connect(g); mFM(q, f * 1.004, 1, 0.8, 1.9, 0.03, t, end); }
  else if (type === 'sax') { shape(0.17, 0.03, 0.8, 0.12); vib(mFM(g, f / 1, 2, 0.5, 0.9, 0.04, t, end), 0.009); const q = c.createGain(); q.gain.value = 0.35; q.connect(g); mFM(q, f, 1, 2.4, 1.2, 0.08, t, end); noiseHit(t, 'bandpass', Math.min(6000, f * 3), 3, 0.025, 0.05, g); }
  else if (type === 'flute') { shape(0.19, 0.045, 0.85, 0.2); vib(mFM(g, f, 1, 0.5, 0.22, 0.06, t, end), 0.007); noiseHit(t, 'bandpass', Math.min(7000, f * 2), 5, 0.03, 0.09, g); }
  else if (type === 'ep') { mEP(f, t, dur, 0.15 * lv); g.disconnect(); }
  else if (type === 'gtr') { const sh = c.createWaveShaper(), fl = c.createBiquadFilter(), pre = c.createGain(); sh.curve = MUS.shape; pre.gain.value = 0.6; fl.type = 'lowpass'; fl.frequency.value = 3400; shape(0.075, 0.005, 0.8, 0.3); pre.connect(sh); sh.connect(fl); fl.connect(g); const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.setValueAtTime(f * 0.97, t); o.frequency.exponentialRampToValueAtTime(f, t + 0.04); o.connect(pre); o.start(t); o.stop(end); vib(o, 0.009); }
  else { const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.setValueAtTime(4200, t); fl.frequency.exponentialRampToValueAtTime(1500, t + 0.3); fl.connect(g); shape(0.075, 0.01, 0.75, 0.15); for (const d of [0.994, 1.006]) { const o = c.createOscillator(); o.type = 'sawtooth'; o.frequency.value = f * d; o.connect(fl); o.start(t); o.stop(end); if (d > 1) vib(o, 0.006); } }
}
