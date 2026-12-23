"""Exercise a clean install in a path containing spaces, without voice weights."""
import json
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import wave

NEW = Path(__file__).resolve().parents[1] / "skills/blood-motion/scripts/new.py"


def run(*cmd):
    sp.run([sys.executable, *cmd], check=True)


with tempfile.TemporaryDirectory() as tmp:
    project = Path(tmp)/"Test film"
    run(NEW, project)
    render = project/"render.py"
    story = project/"story.json"
    old = story.read_bytes()
    if sp.run([sys.executable, NEW, project], capture_output=True).returncode == 0 or old != story.read_bytes():
        raise AssertionError("Overwrote an existing project")
    run(render, "draft")
    run(render, "still", "--at", "2.5")
    assert (project/"out/150.png").read_bytes().startswith(b"\x89PNG")
    # Use a generated audio input that forces the first shot to grow.
    with wave.open(str(project/"clip.wav"), "wb") as w:
        w.setparams((1, 2, 24000, 0, "NONE", "none"))
        w.writeframes(b"\x00\x00"*31440)
    story.write_text(json.dumps([
        dict(scene="studio_left", seconds=1, wav="clip.wav", line="Test the timing."),
        dict(scene="train", seconds=1.5, join="page", sound="page"),
    ]))
    run(render, "final", "--jobs", "3")
    result = project/"out/final.mp4"
    frames = sp.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                              "stream=nb_frames", "-of", "csv=p=0", str(result)])
    assert int(frames) == (58 + 45)*2, frames
    assert "00:00:00,160 --> 00:00:01,470" in (project/"out/captions.srt").read_text()
    story.write_text('[{"scene":"../../outside","seconds":1}]')
    assert sp.run([sys.executable, render, "draft"], capture_output=True).returncode != 0
    story.write_text('[{"scene":"concert","seconds":1.1,"sound":"pop"}]')
    run(render, "draft", "--jobs", "1")
    assert not (project/"out/captions.srt").read_bytes()
print("Smoke test passed")
