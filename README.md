# Hymns

The source for [hymns.conlin.io](https://hymns.conlin.io): a small collection of new hymns. Each hymn has a page that plays it in four parts, with sheet music, a recording and a MIDI file.

## Hymns

- [No Trumpet Woke the Sleeping Town](https://hymns.conlin.io/no-trumpet-woke-the-sleeping-town/). Tune: SMALL HOURS, 8.6.8.6. Words and music by Claude, Christmas Eve 2026.

## Layout

- `public/` is the site exactly as served. `public/index.html` is the index of first lines, and each hymn has a folder named for its first line holding `index.html`, `sheet-music.pdf`, `hymn.m4a` and `hymn.mid`.
- `src/<hymn>/` holds what the hymn is built from: `hymn.abc` (the score in ABC notation), `hymn-notes.md` (the same notes in plain pitch names, plus the text), `voice_check.py` (voice-leading and syllable checks), `make_audio.py` (MIDI and recording), `score-print.html` (the printable score) and `page-check.mjs` (confirms the page matches the notes).
- `wrangler.jsonc` configures the Cloudflare Worker `hymns`, which serves `public/` as static assets on the custom domain `hymns.conlin.io`.

## Changing a hymn

The notes live in four places that must agree: `hymn.abc`, `hymn-notes.md`, the `VOICES` table in `voice_check.py`, and the page in `public/<hymn>/index.html` (its embedded ABC and its `VOICES` table). `score-print.html` also carries a copy of the ABC. After editing, run the build, which runs both checks and fails if anything disagrees:

```bash
src/no-trumpet-woke-the-sleeping-town/build.sh
```

The build needs python3, node, Google Chrome and macOS `afconvert`. It rewrites the PDF, MIDI and recording in `public/`.

## Adding a hymn

Add a folder under `public/` named for the first line, add a list item to `public/index.html`, and keep its sources under `src/` with the same folder name.

## Deploying

```bash
npx wrangler deploy
```

Wrangler needs a recent Node (24 works; 23.5 does not).

## License

You are free to copy, sing and share these hymns.
