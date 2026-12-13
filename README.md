# Japanese / German audio texts

Lovecraft stories in simple Japanese with German translation – as text and as MP3s for listening practice
(two neural voices via edge-tts, ffmpeg, all in Docker).

## Stories
| File | Title |
|---|---|
| `shadow-over.innsmouth.txt` | 影がインスマスをおおう – Die Schatten über Innsmouth |
| `cthulhus-ruf.txt` | クトゥルフの呼び声 – Cthulhus Ruf |
| `berge-des-wahnsinns.txt` | 狂気の山脈 – Berge des Wahnsinns |
| `farbe-aus-dem-all.txt` | Die Farbe aus dem All |
| `herbert-west-der-wiedererwecker.txt` | ハーバート・ウェスト ― 蘇る者 – Herbert West, der Wiedererwecker |

## Text format
```
# 影がインスマスをおおう          ← title (Japanese + German line)
# Die Schatten über Innsmouth
## 1. インスマスへの旅            ← chapter (第1章 … or 1. …): each one becomes its own MP3
## 1. Die Reise nach Innsmouth
🇯🇵 ロバート・オルムステッドは若い男性です。
🇩🇪 Robert Olmstead ist ein junger Mann.
---                              ← longer pause
```
Each sentence is usually read JP, DE, JP, DE, JP. Lines without 🇯🇵 / 🇩🇪 are skipped.
Headings may use `#` or `##`, with or without a marker; the chapter number decides where a new MP3 starts.

## Requirements
Docker Desktop with WSL integration enabled for your distro (Settings → Resources → WSL Integration),
internet access (edge-tts uses Microsoft's online voices).

## Usage
```
docker compose build                                   # once (and after changes to the Dockerfile)
docker compose run --rm tts                            # all *.txt → audio/<name>/
docker compose run --rm tts shadow-over.innsmouth.txt  # one story
```
Output: `audio/<name>/<name>-01.mp3 …` one per chapter, plus `<name>-complete.mp3`.
Clips are cached in `audio/.cache` – reruns only fetch new or changed lines.

## Settings
In `docker-compose.yml`, or once on the command line:

| Variable | Default | |
|---|---|---|
| `VOICE_JA` | `ja-JP-NanamiNeural` | alt. `ja-JP-KeitaNeural` |
| `VOICE_DE` | `de-DE-KatjaNeural` | alt. `de-DE-ConradNeural` |
| `RATE_JA` / `RATE_DE` | `-10%` / `+0%` | speaking rate |
| `PAUSE_LINE` / `PAUSE_BLOCK` / `PAUSE_CHAPTER` | `1.0` / `2.0` / `3.0` | seconds |
| `OUT_DIR` | `audio` | |

Example: `VOICE_JA=ja-JP-KeitaNeural RATE_JA=-20% docker compose run --rm tts cthulhus-ruf.txt`
