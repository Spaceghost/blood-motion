# /// script
# requires-python = ">=3.10,<3.14"
# dependencies = ["kokoro-onnx==0.6.1", "soundfile", "numpy"]
# ///
"""Run with uv. Reuse local model weights and unchanged lines."""
import hashlib
import os
from pathlib import Path

import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro
from timeline import OUT, read_story

root = Path(os.environ.get("KOKORO_HOME", "~/.cache/hyperframes/tts")).expanduser()
model = root/"models/kokoro-v1.0.onnx"
voices = root/"voices/voices-v1.0.bin"
name = os.environ.get("KOKORO_VOICE", "af_heart")
engine = None
for i, row in enumerate(read_story()):
    line = row.get("line", "").strip()
    if not line or "wav" in row:
        continue
    if not model.is_file() or not voices.is_file():
        raise SystemExit(f"Set KOKORO_HOME to a folder containing {model.relative_to(root)} and {voices.relative_to(root)}")
    digest = hashlib.sha256(repr((line, name, model.stat().st_mtime_ns, voices.stat().st_mtime_ns, root, Path(__file__).read_bytes())).encode()).hexdigest()
    cached = OUT/f"{digest}.wav"
    if not cached.exists():
        if engine is None:
            engine = Kokoro(str(model), str(voices))
        samples, rate = engine.create(line, voice=name, speed=0.965, lang="en-us")
        active = np.where(abs(samples) > .007)[0]
        if not len(active):
            raise SystemExit(f"Silent narration at shot {i+1}")
        samples = samples[max(0, active[0]-600):active[-1]+2400].copy()
        n = min(len(samples), 1200)
        samples[-n:] *= np.linspace(1, 0, n)
        tmp = cached.with_suffix(".tmp.wav")
        sf.write(tmp, samples, rate, subtype="PCM_16")
        tmp.replace(cached)
    (OUT/f"tts-{i}.wav").write_bytes(cached.read_bytes())
