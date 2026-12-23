"""Compile the storyboard into a Blood schedule and a matching SRT file."""
import array
import json
import math
import re
import sys
import textwrap
import wave
from pathlib import Path

OUT = Path("out")
SOUNDS = {
    "none": "",
    "sweep": "fx.whoosh(ns(@),485.0,190.0,1350.0,-0.27,0.37,.Tactile)",
    "chime": "fx.chime(ns(@),587.33,1900.0,0.3,0.17,0.14)",
    "page": "fx.page_flip(ns(@),-0.2,0.24)",
    "sparkle": "fx.chime(ns(@),880.0,1100.0,0.22,0.28,0.1)",
    "pop": "fx.modal_pop(ns(@),0.12)",
}
JOINS = {"cut", "page", "gear", "clock", "joint", "yarn"}


def read_story():
    rows = json.loads(Path("story.json").read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("story.json needs a nonempty array of shots")
    for i, row in enumerate(rows):
        if not isinstance(row, dict) or set(row) - {"scene", "line", "seconds", "sound", "join", "wav"}:
            raise ValueError(f"Unknown fields in shot {i+1}")
        scene, seconds = row.get("scene"), row.get("seconds")
        if not isinstance(scene, str) or not re.fullmatch(r"[a-z][a-z0-9_]*", scene):
            raise ValueError(f"Invalid scene name in shot {i+1}")
        if type(seconds) not in (int, float) or not 1 <= seconds <= 600:
            raise ValueError(f"Shot {i+1} needs seconds between 1 and 600")
        if row.get("sound", "none") not in SOUNDS or row.get("join", "cut") not in JOINS:
            raise ValueError(f"Unknown sound or join in shot {i+1}")
        if not isinstance(row.get("line", ""), str):
            raise ValueError(f"Invalid caption in shot {i+1}")
        if "wav" in row:
            path = Path(row["wav"]).resolve()
            if path.suffix.lower() != ".wav" or Path.cwd() not in path.parents or not path.is_file():
                raise ValueError(f"Shot {i+1} needs a local WAV inside the project")
    return rows


def envelope(path):
    with wave.open(str(path)) as f:
        if f.getnchannels() != 1 or f.getsampwidth() != 2 or not f.getnframes():
            raise ValueError(f"Expected nonempty 16-bit mono PCM in {path}")
        samples = array.array("h", f.readframes(f.getnframes()))
        if sys.byteorder == "big":
            samples.byteswap()
        step = f.getframerate() // 50
    return [0]*8 + [min(100, round(math.sqrt(sum(v*v for v in samples[i:i+step])/step)/48))
                    for i in range(0, len(samples), step)]


def timestamp(seconds):
    h, ms = divmod(round(seconds*1000), 3600000)
    m, ms = divmod(ms, 60000)
    return f"{h:02}:{m:02}:{ms//1000:02},{ms%1000:03}"


def captions(caps, line, start, duration):
    # Balance the two lines and avoid a very short final subtitle.
    line = " ".join(line.split())
    lines = textwrap.wrap(line, width=39)
    if len(lines) > 1:
        target = 2 * math.ceil(len(lines)/2)
        for width in range(1, 40):
            balanced = textwrap.wrap(line, width=width, break_long_words=False)
            if len(balanced) <= target and all(len(s) <= 39 for s in balanced):
                lines = balanced
                break
    groups = ["\n".join(lines[i:i+2]) for i in range(0, len(lines), 2)]
    total = sum(map(len, groups))
    for group in groups:
        end = start + duration*len(group)/total
        caps.append(f"{len(caps)+1}\n{timestamp(start)} --> {timestamp(end)}\n{group}\n\n")
        start = end


def compile_story(rows, voices):
    shots, joins, audio, caps = [], [], [], []
    frames = 0
    for i, row in enumerate(rows):
        start = frames/30
        scene = row["scene"]
        wav = voices.get(i)
        spoken = 0
        if wav:
            with wave.open(str(wav)) as f:
                spoken = f.getnframes()/f.getframerate()
            if spoken <= 0:
                raise ValueError(f"Empty voice in shot {i+1}")
            audio.append(f'    mix.mix_buffer(audio.decode_wav(std.sys.Fs.read("out/voice-{i}.wav")?)?,ns({start+0.16:.6f}),0.0)')
        frames += math.ceil(30 * max(row["seconds"], spoken + 0.60))
        end = frames/30
        seconds = end - start
        print(f"{start:7.2f} – {end:7.2f}  {scene}")
        captions(caps, row.get("line", ""), start+0.16, spoken or seconds-0.32)
        elapsed = f"(t-{start:.6f})"
        if scene in ("studio_left", "studio_right"):
            env = envelope(wav) if wav else [0]
            side = 0.0 if scene == "studio_left" else 1.0
            call = f"studio({elapsed},{env},{side})"
        else:
            call = f"{scene}({elapsed}/{seconds:.6f})"
        shots.append(f"    if t<{end:.6f} {{ return {call} }}" if i+1 < len(rows) else "    "+call)
        join = row.get("join", "cut")
        if i and join != "cut":
            expr = f"leaf({elapsed})" if join == "page" else f'shutter({elapsed},"{join}")'
            joins.append(f"    if std.f32.abs({elapsed})<0.42 {{ return {expr} }}")
        sound = row.get("sound", "none")
        if sound != "none":
            at = max(0, start - 0.27) if sound == "sweep" else start+0.06
            audio.append("    "+SOUNDS[sound].replace("@", f"{at:.6f}"))
    source = ["namespace film", "", f"pub const LENGTH:f32={frames/30:.6f}",
              "fn shot(t:f32) -> str {", *shots, "}",
              "fn transition(t:f32) -> str {", *joins, '    ""', "}",
              "fn cues(mut mix:audio.sfx.Track,mut fx:audio.sfx.Track) needs { std.sys.Fs } fails { audio.Error, std.sys.IoError } {",
              *audio, "}", ""]
    Path("schedule.blood").write_text("\n".join(source))
    (OUT/"captions.srt").write_text("".join(caps), encoding="utf-8")
    return frames
