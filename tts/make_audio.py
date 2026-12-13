#!/usr/bin/env python3
"""Turn a bilingual text (🇯🇵 / 🇩🇪 line markers) into MP3s: one per chapter + the whole book.

Text format:
  # / ## heading         (marker optional, language detected by Japanese characters)
  🇯🇵 …                  Japanese line
  🇩🇪 …                  German line
  ---                   longer pause
A new file starts at each new chapter number in a Japanese heading (第3章 / 3.), whatever the
heading level or how often it is repeated; the title belongs to the first chapter.
Clips are cached in <out>/.cache, so repeated sentences and reruns cost nothing.
"""
import asyncio
import hashlib
import os
import re
import subprocess
import sys
from pathlib import Path

import edge_tts

VOICES = {"ja": os.environ.get("VOICE_JA", "ja-JP-NanamiNeural"),
          "de": os.environ.get("VOICE_DE", "de-DE-KatjaNeural")}
RATES = {"ja": os.environ.get("RATE_JA", "-10%"),
         "de": os.environ.get("RATE_DE", "+0%")}
PAUSE_LINE = float(os.environ.get("PAUSE_LINE", "1.0"))
PAUSE_BLOCK = float(os.environ.get("PAUSE_BLOCK", "2.0"))
PAUSE_CHAPTER = float(os.environ.get("PAUSE_CHAPTER", "3.0"))
OUT_DIR = Path(os.environ.get("OUT_DIR", "audio"))

JAPANESE = re.compile(r"[぀-ヿ㐀-鿿]")
MARKERS = {"🇯🇵": "ja", "🇩🇪": "de"}
CHAPTER = re.compile(r"(?:第\s*(\d+)\s*章|(\d+)\.)")   # 第3章 / 3.


def parse(path):
    """Return chapters: list of (name, items); item = ('say', lang, text) or ('pause', seconds)."""
    chapters, items, chapter = [], [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue
        if line == "---":
            items.append(("pause", PAUSE_BLOCK))
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            text = line.lstrip("#").strip().removeprefix("🇯🇵").removeprefix("🇩🇪").strip()
            lang = "ja" if JAPANESE.search(text) else "de"
            number = CHAPTER.match(text) if lang == "ja" else None
            if number:
                key = number.group(1) or number.group(2)
                if chapter is not None and key != chapter:   # next chapter → new file
                    chapters.append(items)
                    items = []
                chapter = key
            items += [("say", lang, text), ("pause", PAUSE_LINE if lang == "ja" else PAUSE_CHAPTER)]
            continue
        for marker, lang in MARKERS.items():
            if line.startswith(marker):
                items += [("say", lang, line[len(marker):].strip()), ("pause", PAUSE_LINE)]
                break
        else:
            print(f"  ! no language marker, skipped: {line}", file=sys.stderr)
    if items:
        chapters.append(items)
    return chapters


def run(*cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


async def clip(cache, lang, text):
    voice, rate = VOICES[lang], RATES[lang]
    key = hashlib.sha1(f"{voice}|{rate}|{text}".encode()).hexdigest()[:16]
    target = cache / f"{lang}-{key}.mp3"
    if not target.exists():
        tmp = target.with_suffix(".part.mp3")
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text, voice, rate=rate).save(str(tmp))
                break
            except Exception as exc:  # network hiccups
                if attempt == 2:
                    raise
                print(f"  retry ({exc})", file=sys.stderr)
                await asyncio.sleep(2)
        tmp.rename(target)
    return target


def silence(cache, seconds):
    target = cache / f"silence-{seconds:.2f}.mp3"
    if not target.exists():
        run("ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
            "-t", f"{seconds}", "-c:a", "libmp3lame", "-b:a", "48k", str(target))
    return target


def concat(parts, target):
    listfile = target.with_suffix(".txt")
    listfile.write_text("".join(f"file '{p.resolve()}'\n" for p in parts), encoding="utf-8")
    run("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(listfile),
        "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", str(target))
    listfile.unlink()


async def build(path):
    print(f"{path.name}")
    out = OUT_DIR / path.stem
    cache = OUT_DIR / ".cache"
    out.mkdir(parents=True, exist_ok=True)
    cache.mkdir(parents=True, exist_ok=True)
    chapter_files = []
    for no, items in enumerate(parse(path), start=1):
        parts = []
        for item in items:
            if item[0] == "say":
                parts.append(await clip(cache, item[1], item[2]))
            else:
                parts.append(silence(cache, item[1]))
        target = out / f"{path.stem}-{no:02d}.mp3"
        concat(parts, target)
        chapter_files.append(target)
        print(f"  → {target}")
    full = out / f"{path.stem}-complete.mp3"
    gap = silence(cache, PAUSE_CHAPTER)
    concat([p for f in chapter_files for p in (f, gap)][:-1], full)
    print(f"  → {full}")


def main():
    files = [Path(a) for a in sys.argv[1:]] or sorted(Path(".").glob("*.txt"))
    if not files:
        sys.exit("no *.txt files found")
    for f in files:
        asyncio.run(build(f))


if __name__ == "__main__":
    main()
