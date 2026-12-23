"""Build and verify a local Blood film. Run from this folder."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import shutil
import subprocess as sp
import tempfile
import xml.etree.ElementTree as ET

from timeline import OUT, compile_story, read_story

FILM = str(OUT / "film")
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]


def run(cmd):
    sp.run(cmd, check=True)


def prepare(narrate):
    OUT.mkdir(exist_ok=True)
    ET.parse("art.svg")
    ET.fromstring("<defs>" + Path("scenery.svg").read_text() + "</defs>")
    rows = read_story()
    if narrate:
        run(["uv", "run", "--no-project", "--python", "3.12", "speak.py"])
    voices = {}
    for i, row in enumerate(rows):
        source = row.get("wav")
        if not source and narrate and row.get("line", "").strip():
            source = OUT/f"tts-{i}.wav"
        if source:
            dest = OUT/f"voice-{i}.wav"
            run(FF + ["-i", str(source), "-ac", "1", "-ar", "24000", "-c:a", "pcm_s16le", str(dest)])
            voices[i] = dest
    frames = compile_story(rows, voices)
    for cmd in (["pkg", "fetch"], ["check"], ["test"], ["build", "film.main", "-o", FILM]):
        run(["blood", *cmd])
    return frames


def encode(part, a, b, fps, size):
    mode = "draft" if fps == 30 else "run"
    with sp.Popen([FILM, mode, str(a), str(b)], stdout=sp.PIPE) as renderer:
        try:
            sp.run(FF + ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", size, "-framerate", str(fps),
                         "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
                         "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                         "-c:v", "libx264", "-threads", "4", "-preset", "fast" if fps == 60 else "veryfast",
                         "-crf", "16" if fps == 60 else "22", str(part)], stdin=renderer.stdout, check=True)
        finally:
            renderer.stdout.close()
        if renderer.wait():
            raise SystemExit(f"Blood failed in frames [{a},{b}). Check SVG and camera coverage.")


def verify(path, count, fps, size, subtitles):
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]))
    streams = {s["codec_type"]: s for s in info["streams"]}
    v, a = streams["video"], streams["audio"]
    if (v["codec_name"] != "h264" or int(v["nb_frames"]) != count or v["avg_frame_rate"] != f"{fps}/1"
            or f'{v["width"]}x{v["height"]}' != size or a["codec_name"] != "aac"
            or abs(float(a["duration"])-count/fps) > 0.06 or subtitles != ("subtitle" in streams)):
        raise SystemExit(f"Stream mismatch in {path}")
    run(FF + ["-xerror", "-i", str(path), "-f", "null", "-"])


def render(mode, frames, jobs):
    fps, size = (30, "960x540") if mode == "draft" else (60, "1920x1080")
    count = frames * (fps // 30)
    # MP4 concat rounds each part to milliseconds. Use exact 100 ms
    # boundaries at either frame rate, leaving the remainder in the last part.
    step = fps // 10
    cuts = [(count*i//jobs)//step*step for i in range(jobs)] + [count]
    run([FILM, "score"])
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        folder = Path(tmp)
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            tasks = [pool.submit(encode, folder/f"{i}.mp4", cuts[i], cuts[i+1], fps, size)
                     for i in range(jobs)]
            for task in tasks:
                task.result()
        listing = folder/"parts.txt"
        listing.write_text("".join(f"file '{i}.mp4'\n" for i in range(jobs)))
        target = folder/f"{mode}.mp4"
        cmd = FF + ["-f", "concat", "-i", str(listing), "-i", "out/mix.wav"]
        subs = (OUT/"captions.srt").stat().st_size > 0
        if subs:
            cmd += ["-i", "out/captions.srt", "-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:s", "mov_text"]
        run(cmd + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(target)])
        verify(target, count, fps, size, subs)
        target.replace(OUT/target.name)
    print(f"Verified out/{mode}.mp4  {size}  {fps} fps  {count/fps:.2f} s")


def main():
    os.chdir(Path(__file__).resolve().parent)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["draft", "final", "still"])
    parser.add_argument("--narrate", action="store_true", help="Speak English lines with local Kokoro")
    parser.add_argument("--at", type=float, default=0, help="Time in seconds for still")
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), choices=range(1, 9))
    args = parser.parse_args()
    for tool in ["blood", "ffmpeg", "ffprobe"] + (["uv"] if args.narrate else []):
        if not shutil.which(tool):
            parser.error(f"Missing {tool} on PATH")
    frames = prepare(args.narrate)
    if args.mode == "still":
        if not 0 <= args.at < frames/30:
            parser.error("--at is outside this film")
        n = int(args.at*60)
        run([FILM, "still", str(n), str(n+1)])
        print(f"out/{n}.png")
    else:
        render(args.mode, frames, args.jobs)


if __name__ == "__main__":
    main()
