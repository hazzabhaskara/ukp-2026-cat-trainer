"""Validate data/questions.json schema, uniqueness, chapter distribution, and integrity."""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = ROOT / "data" / "questions.json"

VALID_CHAPTERS = {
    "Bea Meterai",
    "KUP, PPSP & Pengadilan Pajak",
    "PBB-P5L",
    "PPh OP & PPh 21",
    "PPh Badan & Akuntansi Pajak",
    "PPh Potong/Pungut",
    "PPN & SPT PPN",
}
VALID_LEVELS = {"A", "B"}
VALID_TYPES = {"konsep", "kasus", "hitungan", "jebakan"}


def main() -> int:
    if not QUESTIONS_PATH.exists():
        print(f"ERROR: {QUESTIONS_PATH} not found", file=sys.stderr)
        return 1

    data = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        print("ERROR: Root JSON must be a list", file=sys.stderr)
        return 1

    total = len(data)
    if total < 1000:
        print(f"ERROR: Expected >= 1000 questions, found {total}", file=sys.stderr)
        return 1

    seen_texts = set()
    errors = []
    chapters = Counter()
    levels = Counter()
    answers = Counter()

    for idx, q in enumerate(data, start=1):
        if q.get("id") != idx:
            errors.append(f"Item {idx} has mismatched id={q.get('id')}")
        ch = q.get("chapter")
        if ch not in VALID_CHAPTERS:
            errors.append(f"ID {idx}: invalid chapter '{ch}'")
        chapters[ch] += 1

        lvl = q.get("level")
        if lvl not in VALID_LEVELS:
            errors.append(f"ID {idx}: invalid level '{lvl}'")
        levels[lvl] += 1

        qt = q.get("type")
        if qt not in VALID_TYPES:
            errors.append(f"ID {idx}: invalid type '{qt}'")

        text = (q.get("text") or "").strip()
        if not text:
            errors.append(f"ID {idx}: empty text")
        norm = re.sub(r"\s+", " ", text.lower())
        if norm in seen_texts:
            errors.append(f"ID {idx}: duplicate question text: {text[:70]}")
        seen_texts.add(norm)

        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) != 4:
            errors.append(f"ID {idx}: options must be list of 4")
        else:
            cleaned = [str(o).strip() for o in opts]
            if any(not o for o in cleaned) or len(set(cleaned)) != 4:
                errors.append(f"ID {idx}: options must be 4 distinct non-empty strings -> {cleaned}")

        ans = q.get("answer")
        if not isinstance(ans, int) or ans not in (0, 1, 2, 3):
            errors.append(f"ID {idx}: invalid answer index '{ans}'")
        else:
            answers[ans] += 1

        exp = (q.get("explanation") or "").strip()
        if not exp:
            errors.append(f"ID {idx}: empty explanation")

    if errors:
        print(f"VALIDATION FAILED with {len(errors)} errors:", file=sys.stderr)
        for e in errors[:25]:
            print("  -", e, file=sys.stderr)
        return 1

    # Ensure answer distribution isn't overly skewed (each option >= 18% and <= 32%)
    for k in range(4):
        pct = answers[k] / total * 100
        if pct < 18 or pct > 32:
            print(f"WARNING: Answer option {k} skew: {pct:.1f}% ({answers[k]}/{total})", file=sys.stderr)

    print(f"PASS: {total} unique, valid UKP 2026 questions.")
    print("Chapters:", dict(chapters))
    print("Levels:", dict(levels))
    print("Answers:", dict(sorted(answers.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
