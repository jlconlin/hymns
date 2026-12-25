# Music

The source for [music.conlin.io](https://music.conlin.io): new music to hear, learn and sing. The site is divided into collections, and the first is [Hymns](https://music.conlin.io/hymns/). Each hymn has a page that plays it in four parts, with sheet music, a recording and a MIDI file.

## Hymns

- [No Trumpet Woke the Sleeping Town](https://music.conlin.io/hymns/no-trumpet-woke-the-sleeping-town/). Tune: SMALL HOURS, 8.6.8.6. Words and music by Claude, Christmas Eve 2026.

## Layout

- `public/` is the site exactly as served. `public/index.html` is the home page, which lists the collections.
- `public/hymns/` is the hymn collection. `public/hymns/index.html` is the index of first lines, and each hymn has a folder named for its first line holding `index.html`, `sheet-music.pdf`, `hymn.m4a` and `hymn.mid`.
- `src/hymns/<hymn>/` holds what the hymn is built from: `hymn.abc` (the score in ABC notation), `hymn-notes.md` (the same notes in plain pitch names, plus the text), `voice_check.py` (voice-leading and syllable checks), `make_audio.py` (MIDI and recording), `score-print.html` (the printable score) and `page-check.mjs` (confirms the page matches the notes).
- `wrangler.jsonc` configures the Cloudflare Worker `music`, which serves `public/` as static assets on the custom domain `music.conlin.io`.

## Changing a hymn

The notes live in four places that must agree: `hymn.abc`, `hymn-notes.md`, the `VOICES` table in `voice_check.py`, and the page in `public/hymns/<hymn>/index.html` (its embedded ABC and its `VOICES` table). `score-print.html` also carries a copy of the ABC. After editing, run the build, which runs both checks and fails if anything disagrees:

```bash
src/hymns/no-trumpet-woke-the-sleeping-town/build.sh
```

The build needs python3, node, Google Chrome and macOS `afconvert`. It rewrites the PDF, MIDI and recording in `public/hymns/`.

## Adding a hymn

Add a folder under `public/hymns/` named for the first line, add a list item to `public/hymns/index.html`, update the hymn count on `public/index.html`, and keep its sources under `src/hymns/` with the same folder name.

## Adding a collection

Add a folder under `public/` (for example `public/songs/`) with its own `index.html`, add a list item to `public/index.html`, and keep its sources under `src/` in a folder of the same name.

## Deploying

```bash
npx wrangler deploy
```

Wrangler needs a recent Node (24 works; 23.5 does not).

## License

You are free to copy, sing and share this music.
