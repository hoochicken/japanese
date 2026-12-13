# CLAUDE.md – japanese

Owner's Japanese learning project: Lovecraft stories retold in simple Japanese with a German translation,
turned into MP3 audio for listening practice. Overview and usage for people: `README.md`.

## Layout
- `*.txt` – one story per file (text format below), file name = output name
- `audio/<name>/` – generated MP3s (`<name>-01.mp3 …` per chapter, `<name>-complete.mp3`);
  `audio/*.jpg` – cover images (owner's)
- `audio/.cache/` – one clip per sentence/voice/speed (hash name); safe to delete, costs a re-download
- `tts/make_audio.py` – parser + edge-tts + ffmpeg; `Dockerfile`, `docker-compose.yml` (service `tts`)

## Text format (the script depends on it)
- `🇯🇵 …` Japanese line, `🇩🇪 …` German line – every sentence line needs a marker (unmarked lines are skipped with a warning)
- Pattern per sentence: JP, DE, JP, DE, JP; `---` between sentences (longer pause)
- Headings: `#` or `##`, with or without marker, may be repeated (JP, DE, JP, DE, JP) – all fine.
  **A new MP3 starts at each new chapter number in a Japanese heading** (`第3章 …` or `3. …`); title → chapter 1
- Marking unmarked lines: Japanese characters → 🇯🇵, otherwise 🇩🇪 (NOT "Latin letters → DE": Japanese lines can
  contain Latin typos such as `ドyer`)
- `# 終わり` / `# Ende` at the end

## Rules
- Tools only via docker compose (no host installs): `docker compose build`, `docker compose run --rm tts [file.txt]`
- `tts/` is mounted into the container (always the current script); rebuild only after `Dockerfile` changes
- Voices/speed/pauses: env in `docker-compose.yml` (defaults Nanami / Katja, JA -10 %, pauses 1 / 2 / 3 s)
- edge-tts sends the text to Microsoft's online TTS service – fine for these stories, nothing private in `*.txt`
- Docker runs through Docker Desktop's WSL integration; if `docker` is missing in WSL, ask the owner to enable it
