"""Start an independent film without overwriting an existing project."""
import argparse
import shutil
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("destination", type=Path)
dest = parser.parse_args().destination
if dest.exists() or dest.is_symlink():
    parser.error(f"{dest} already exists. Choose a new folder.")
shutil.copytree(Path(__file__).resolve().parents[1] / "assets" / "film", dest,
                ignore=shutil.ignore_patterns("__pycache__", "out", ".blood", "schedule.blood"))
(dest / ".gitignore").write_text(".blood/\nout/\nschedule.blood\n__pycache__/\n.venv/\n")
print(f"Created {dest}. Edit story.json and scenes.blood, then run python3 render.py draft there.")
