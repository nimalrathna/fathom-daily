#!/usr/bin/env python3
"""Checks Fathom daily dive files before they are published.

Usage: python3 -I tools/validate.py daily/2026-12-04.json [more files...]
       python3 -I tools/validate.py endless/batch.json
Exits non-zero and prints every problem if any file is invalid.
"""
import datetime
import json
import re
import sys
import unicodedata

LAUNCH = datetime.date(2026, 12, 4)
ROUNDS = 7
BATCH_ROUNDS = 28  # the free Endless batch: 4 dives of 7
TIERS = ["shallows", "schooler", "rare", "redHerring"]
COUNTS = {"shallows": (5, 5), "schooler": (15, 25), "rare": (30, 150), "redHerring": (1, 3)}
MIN_DEEP_CUTS = 25
MIN_TOTAL = 200  # answers per prompt across all lists


def key(s):
    """Same normalisation the app uses: no accents/case/punctuation/spaces, leading article dropped."""
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    s = s.replace("&", " and ").replace("'", "")
    words = re.sub(r"[^0-9a-z]+", " ", s).split()
    if len(words) > 1 and words[0] in ("the", "a", "an"):
        words = words[1:]
    return "".join(words)


def check_entry(e, where, problems):
    if not isinstance(e, dict) or not isinstance(e.get("name"), str) or not e["name"].strip():
        problems.append(f"{where}: entry needs a non-empty 'name'")
        return []
    aliases = e.get("aliases")
    if not isinstance(aliases, list) or not all(isinstance(a, str) for a in aliases):
        problems.append(f"{where}: '{e['name']}' needs an 'aliases' list (may be empty)")
        aliases = []
    return [e["name"]] + aliases


def validate(path):
    problems = []
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as exc:  # noqa: BLE001
        return [f"{path}: not valid JSON ({exc})"]

    stem = path.rsplit("/", 1)[-1].removesuffix(".json")
    is_batch = stem == "batch"
    expected_rounds = BATCH_ROUNDS if is_batch else ROUNDS
    if is_batch:
        if not isinstance(data.get("batch"), str) or not data["batch"].strip():
            problems.append("batch file needs a non-empty 'batch' id")
    elif data.get("date") != stem:
        problems.append(f"date '{data.get('date')}' does not match file name '{stem}'")
    try:
        if is_batch:
            raise LookupError
        day = datetime.date.fromisoformat(stem)
        expected = (day - LAUNCH).days + 1
        if data.get("number") != expected:
            problems.append(f"number should be {expected} for {stem}, got {data.get('number')}")
    except LookupError:
        pass
    except ValueError:
        problems.append(f"file name '{stem}' is not yyyy-MM-dd")

    rounds = data.get("rounds")
    if not isinstance(rounds, list) or len(rounds) != expected_rounds:
        return problems + [f"need exactly {expected_rounds} rounds"]

    seen_prompts = set()
    for i, r in enumerate(rounds, 1):
        where = f"round {i}"
        prompt = r.get("prompt", "")
        if not isinstance(prompt, str) or len(prompt) < 8:
            problems.append(f"{where}: missing prompt text")
        if key(prompt) in seen_prompts:
            problems.append(f"{where}: duplicate prompt")
        seen_prompts.add(key(prompt))
        if not r.get("category"):
            problems.append(f"{where}: missing category")

        a = r.get("answers") or {}
        for field in ("pearlBlurb", "validityRule"):
            if not isinstance(a.get(field), str) or not a[field].strip():
                problems.append(f"{where}: answers.{field} must be a non-empty string")

        owner = {}

        names_seen = set()

        def claim(forms, label):
            names = {forms[0]} if forms else set()
            done = set()
            for form in forms:
                k = key(form)
                if not k or k in done:
                    continue
                done.add(k)
                if k in owner and owner[k] != label:
                    problems.append(f"{where}: '{form}' appears in both {owner[k]} and {label}")
                elif k in names_seen and form in names:
                    problems.append(f"{where}: '{form}' is listed twice")
                if form in names:
                    names_seen.add(k)
                owner.setdefault(k, label)

        for tier in TIERS:
            lst = a.get(tier)
            lo, hi = COUNTS[tier]
            if not isinstance(lst, list) or not lo <= len(lst) <= hi:
                problems.append(f"{where}: answers.{tier} needs {lo}-{hi} entries, has {len(lst) if isinstance(lst, list) else 'none'}")
                continue
            names = set()
            for e in lst:
                forms = check_entry(e, f"{where} {tier}", problems)
                if forms:
                    if key(forms[0]) in names:
                        problems.append(f"{where}: '{forms[0]}' listed twice in {tier}")
                    names.add(key(forms[0]))
                    claim(forms, tier)

        pearl = a.get("pearl")
        if isinstance(pearl, list):
            problems.append(f"{where}: pearl must be ONE entry, not a list")
        else:
            claim(check_entry(pearl, f"{where} pearl", problems), "pearl")

        deep = r.get("deepCuts")
        if not isinstance(deep, list) or len(deep) < MIN_DEEP_CUTS:
            problems.append(f"{where}: deepCuts needs at least {MIN_DEEP_CUTS} entries")
        else:
            for e in deep:
                claim(check_entry(e, f"{where} deepCuts", problems), "deepCuts")
        total = sum(len(a.get(t) or []) for t in TIERS) + 1 + (len(deep) if isinstance(deep, list) else 0)
        # A complete closed set (all 118 elements, all 88 constellations) can't reach the minimum.
        if total < MIN_TOTAL and r.get("closedSet") is not True:
            problems.append(f"{where}: only {total} answers; list at least {MIN_TOTAL} (more real answers, "
                            f"including look-alikes of listed ones)")

    return [f"{path}: {p}" for p in problems]


def main(paths):
    if not paths:
        print(__doc__)
        return 2
    all_problems = []
    for p in paths:
        all_problems += validate(p)
    for p in all_problems:
        print("✗", p)
    if not all_problems:
        print(f"✓ {len(paths)} file(s) valid")
    return 1 if all_problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
