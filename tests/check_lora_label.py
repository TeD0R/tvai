#!/usr/bin/env python3
"""tools/lora/label_dataset.py finish(): instrumental flag from the LM lyrics and the trigger tag. No model runs.

    python3 tests/check_lora_label.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools" / "lora"))
import label_dataset as m  # noqa: E402

results = []


def check(name, good, detail=""):
    results.append(good)
    print(("PASS" if good else "FAIL") + f" {name}" + (f": {detail}" if detail else ""))


out = m.finish([{"caption": "a", "lyrics": "", "language": "ar"},
                {"caption": "b", "lyrics": "[Instrumental]", "language": "en"},
                {"caption": "c", "lyrics": "[Verse]\nya leil", "language": "ar", "is_instrumental": True}], "tvhouse")
check("empty LM lyrics make the clip instrumental", out[0]["is_instrumental"] and out[0]["lyrics"] == "[Instrumental]"
      and out[0]["language"] == "unknown", str(out[0]))
check("[Instrumental] from the LM stays instrumental", out[1]["is_instrumental"] and out[1]["language"] == "unknown")
check("sung lyrics mark the clip as vocal and keep the lyrics",
      out[2]["is_instrumental"] is False and out[2]["lyrics"] == "[Verse]\nya leil" and out[2]["language"] == "ar")
check("every clip gets the trigger tag", all(s["custom_tag"] == "tvhouse" for s in out))

from types import SimpleNamespace as NS  # noqa: E402

samples = [NS(filename=f, caption="", labeled=False, lyrics="", bpm=120, id=f"id{i}", audio_path=f"/a/{f}")
           for i, f in enumerate(("a.wav", "b.wav", "c.wav"))]
records = [{"status": "✅ Labeled: a.wav", "filename": "a.wav", "caption": "warm groove", "lyrics": "[Verse]\nx",
            "labeled": True, "id": "old", "audio_path": "/old/a.wav"},
           {"status": "❌ Failed to encode audio: b.wav", "filename": "b.wav", "caption": "", "labeled": False},
           {"status": "✅ Labeled: c.wav", "filename": "c.wav", "caption": "first", "labeled": True},
           {"status": "❌ Failed to encode audio: c.wav", "filename": "c.wav", "caption": "", "labeled": False}]
n_restored = m.restore(samples, records)
check("a clip labelled in an earlier run gets its label back", samples[0].labeled and samples[0].caption ==
      "warm groove" and samples[0].lyrics == "[Verse]\nx", str(samples[0]))
check("restoring keeps this run's id and path", samples[0].id == "id0" and samples[0].audio_path == "/a/a.wav")
check("a clip that only failed stays unlabelled, so it is labelled again", not samples[1].labeled)
check("a later failure does not undo an earlier good label", samples[2].labeled and samples[2].caption == "first")
check("restore counts the clips it restored", n_restored == 2, str(n_restored))
check("missing() names the clips without a label", m.missing(samples) == ["b.wav"], str(m.missing(samples)))

n = sum(results)
print(f"total: {n} PASS, {len(results) - n} FAIL")
sys.exit(0 if n == len(results) else 1)
