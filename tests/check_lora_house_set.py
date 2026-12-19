#!/usr/bin/env python3
"""tools/lora/make_house_set.py: track selection and the training window. No audio is read.

    python3 tests/check_lora_house_set.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools" / "lora"))
import make_house_set as m  # noqa: E402

results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


files = [Path(n) for n in ("064 - AMÉMÉ - TORERO.mp3", "AMEME - TORERO.flac", "Tebra - Zora.mp3",
                           "Vanco ft AYA - Ma Tnsani (Yalla Habibi) (Radio Edit) Clean.mp3",
                           "HAFT, Hrag Mikkel - The Shahoor's Palace.flac",
                           "HAFT, Hrag Mikkel, Pambouk - The Shahoor's Palace (Hrag Mikkel & Pambouk Remix).flac",
                           "Solidmind - Ameni.mp3")]
kept, excluded = m.select(files)
names = [p.name for p in kept]
check("the flac wins over the numbered mp3 of the same title",
      "AMEME - TORERO.flac" in names and "064 - AMÉMÉ - TORERO.mp3" not in names, str(names))
check("a title with a banned phrase is excluded, with the reason",
      any("Habibi" in f.name and "banned" in why for f, why in excluded), str(excluded))
check("a remix is not taken for a duplicate", len([n for n in names if "Shahoor" in n]) == 2, str(names))
check("'Ameni' is not caught by the banned word 'yalla' or similar", "Solidmind - Ameni.mp3" in names)
check("every file is either kept or excluded", len(kept) + len(excluded) == len(files))

check("window starts at 20 % of a long track", m.window(600) == (120.0, 240.0), str(m.window(600)))
check("window is moved back to end at the track end", m.window(260) == (20.0, 240.0), str(m.window(260)))
s, d = m.window(300)
check("window ends inside the track", s + d <= 300 and s == 60.0, str((s, d)))
check("a short track is taken whole", m.window(200) == (0.0, 200), str(m.window(200)))
check("clip names are ASCII and end in .wav", m.clip_name("Perry Farrell - Vast Visitation (Sama’ Abdulhadi).mp3")
      == "Perry_Farrell_Vast_Visitation_Sama_Abdulhadi.wav", m.clip_name("Perry Farrell - Vast Visitation (Sama’ Abdulhadi).mp3"))

n = sum(results)
print(f"total: {n} PASS, {len(results) - n} FAIL")
sys.exit(0 if n == len(results) else 1)
