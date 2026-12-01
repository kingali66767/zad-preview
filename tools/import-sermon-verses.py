"""Select the sermon verses from a Quran.com v4 Uthmani response downloaded locally."""

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from sermon_library import ALTERNATE_SECOND_VERSE, SECOND_VERSE, TOPICS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="JSON from https://api.quran.com/api/v4/quran/verses/uthmani")
    args = parser.parse_args()
    data = json.loads(args.source.read_text(encoding="utf-8"))["verses"]
    source = {verse["verse_key"]: verse["text_uthmani"] for verse in data}
    directory = ROOT / "sermon-content"
    references = {SECOND_VERSE, ALTERNATE_SECOND_VERSE}
    for topic in TOPICS:
        sermons = json.loads((directory / f"{topic}.json").read_text(encoding="utf-8"))
        references.update(sermon["verse"] for sermon in sermons)
    missing = references - source.keys()
    if missing:
        parser.error(f"Missing Qur'an verse keys: {', '.join(sorted(missing))}")
    selected = {key: source[key] for key in sorted(references, key=lambda key: tuple(map(int, key.split(":"))))}
    (directory / "quran-verses.json").write_text(json.dumps(selected, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Selected {len(selected)} Qur'an verses.")


if __name__ == "__main__":
    main()
