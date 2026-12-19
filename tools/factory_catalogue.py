"""Catalogue every sample source on the Tonverk card (factory library, Elektron Site packs, user samples) on the card for song building (2026-11-01).

Usage: python3 tools/factory_catalogue.py [card mount] [out csv]
Defaults: /run/media/USER/Tonverk, docs/data/factory-catalogue.csv.
Read only: it never writes to the card.

One row per factory sample, drum set (.eldrum) and multi-sampled instrument (.elmulti):
path (card-relative, as the project sample pool stores it), kind, role, family, name,
seconds, channels, rate, bits, key_name (from the file name), f0_hz and note
(estimated for tonal one-shots; an estimate, not a fact), bpm (from the file name).
"""
import os
import csv, re, struct, sys, wave
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

CARD = Path(sys.argv[1] if len(sys.argv) > 1 else os.path.expandvars("/run/media/$USER/Tonverk"))
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else "docs/data/factory-catalogue.csv")
LIB = CARD / "Elektron/Tonverk Factory Library"

DRUM_ROLES = {"1-Bass drums": "kick", "2-Snares": "snare", "3-Hihats": "hat", "4-Cymbals": "cymbal",
              "5-Toms": "tom", "6-Claps": "clap", "7-Rimshots": "rim", "8-Percussion": "perc"}
TONAL_ROLES = {"Basses": "bass", "Chords": "chord", "Drones": "drone", "Leads": "lead", "Pads": "pad",
               "Phrases": "phrase"}
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
KEY_RE = re.compile(r"\b([A-G](?:#|b)?)(-ish|m|maj|min|sus\d|m\d|maj\d|\d|-mixo| lydian| dorian| phrygian)?\b")


def header(p):
    """Return seconds, channels, rate, bits from the RIFF header, without decoding."""
    with open(p, "rb") as f:
        b = f.read(65536)
    if b[:4] != b"RIFF" or b[8:12] != b"WAVE":
        return None
    i, ch, sr, bits, n = 12, 0, 0, 0, None
    while i + 8 <= len(b):
        cid, size = b[i:i + 4], struct.unpack("<I", b[i + 4:i + 8])[0]
        if cid == b"fmt ":
            _, ch, sr, _, _, bits = struct.unpack("<HHIIHH", b[i + 8:i + 24])
        elif cid == b"data":
            n = size
            break
        i += 8 + size + (size & 1)
    if n is None:
        n = Path(p).stat().st_size - i - 8
    if not (ch and sr and bits):
        return None
    return n / (ch * bits // 8) / sr, ch, sr, bits


def f0(p):
    """Rough fundamental of a tonal one-shot: autocorrelation on 0.05 to 0.65 s, 30 to 1000 Hz."""
    try:
        import tvai
        x = tvai.load(p, mono=True)
    except Exception:
        return None
    x = np.asarray(x, np.float64).reshape(-1)
    sr = 48000
    seg = x[int(0.05 * sr):int(0.65 * sr)]
    if len(seg) < sr // 10 or np.sqrt(np.mean(seg ** 2)) < 1e-4:
        return None
    seg = seg - seg.mean()
    ac = np.fft.irfft(np.abs(np.fft.rfft(seg, 2 * len(seg))) ** 2)[:len(seg)]
    lo, hi = int(sr / 1000), int(sr / 30)
    neg = np.nonzero(ac[lo:hi] < 0)[0]
    if not len(neg):
        return None
    start = lo + int(neg[0])
    lag = start + int(np.argmax(ac[start:hi]))
    if ac[lag] < 0.3 * ac[0]:
        return None
    return sr / lag


def note(hz):
    m = int(round(69 + 12 * np.log2(hz / 440.0)))
    return f"{NOTES[m % 12]}{m // 12 - 1}"


# Other sample sources on the card (user, 2026-11-01: "all from the sd card"). AI folders are left out:
# today's AI output is an archive candidate, and Downloaded Samples/AI is the user's own and stays untouched.
OTHER = [("elektron-site", CARD / "User/Elektron Site"), ("user-download", CARD / "User/Downloaded Samples"),
         ("user-single", CARD / "User/Single Samples"), ("user-drumset", CARD / "User/Drum Sets")]
NAME_ROLES = [(r"\b(BD|KICK|KIK)|KICK", "kick"), (r"\b(SD|SNARE)|SNARE", "snare"), (r"\bCP\b|CLAP", "clap"),
              (r"\bRIM|RIMSHOT", "rim"), (r"\bOH\b|OPEN ?HAT|OPENHAT", "openhat"), (r"\b(HH|CH)\b|HAT|HIHAT", "closedhat"),
              (r"\bCY\b|CYMBAL|CRASH|RIDE", "cymbal"), (r"\b(LT|MT|HT)\b|TOM", "tom"),
              (r"\bPC\b|PERC|CONGA|SHAKER|COWBELL|CLAVE|METAL|BELL|CHIME", "perc"), (r"CHORD", "chord"),
              (r"BASS", "bass"), (r"LEAD|ARP", "lead"), (r"PAD|DRONE", "pad"), (r"\bFX\b|RISER|NOISE|RAIN|OCEAN", "fx"),
              (r"VOCAL|VOX|AAAA", "vox"), (r"LOOP|\d{2,3} ?BPM", "loop"), (r"\bTONE\b", "bass")]


# Hand-set roles for names no rule catches (2026-11-01, a guess from the name, not from listening).
GUESSED = {"MALTESER STUTTER": "fx", "PLINK": "lead", "GRIBBLER": "fx", "BENDER": "fx", "DEAD RINGER": "lead",
           "DR DOOM": "lead", "MYTH": "lead", "NINJA": "lead", "OOLOGY": "lead", "BOING": "fx", "BOOM": "perc",
           "BOZO": "fx", "DOPPLER": "fx", "HEARTBEAT": "perc", "ZZAPPER": "fx", "SIDESTICKWAH": "rim",
           "BS_FX19": "fx", "SFH 36_C": "fx"}


def name_role(rel):
    u = rel.upper()
    stem = u.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    if stem in GUESSED:
        return GUESSED[stem]
    if stem.startswith("TRANSIENT"):
        return "perc"
    for rx, role in NAME_ROLES:
        if re.search(rx, u.rsplit("/", 1)[-1]) or re.search(rx, u.rsplit("/", 2)[-2]):
            return role
    for word, role in (("FELDAUFNAHME", "tex"), ("SUPER GLUE", "tex"), ("IRRATIONAL NOISE", "tex"),
                       ("MELODISCH", "lead"), ("SCHLAGZEUG", "perc"), ("SINGLE CYCLE", "wave"), ("RECORDINGS", "rec")):
        if word in u:
            return role
    return "unknown"


rows = []
for src, base in [("factory", LIB)] + OTHER:
  for p in sorted(base.rglob("*")):
    if not p.is_file() or p.suffix.lower() not in (".wav", ".eldrum", ".elmulti") or p.name.startswith("._"):
        continue
    rel = p.relative_to(CARD).as_posix()
    if "/AI/" in rel + "/":
        continue
    parts = p.relative_to(base).parts
    top = parts[0]
    r = {"path": rel, "source": src, "kind": "", "role": "", "family": "", "name": p.stem, "seconds": "",
         "channels": "", "rate": "", "bits": "", "key_name": "", "f0_hz": "", "note": "", "bpm": ""}
    if src != "factory":
        role = "drumset" if p.suffix == ".eldrum" else name_role(rel)
        kind = {"drumset": "drumset", "chord": "tonal", "bass": "tonal", "lead": "tonal", "pad": "tonal",
                "vox": "tonal", "loop": "loop", "fx": "fx", "tex": "texture", "wave": "wave", "rec": "other"}.get(role, "oneshot" if role != "unknown" else "other")
        r.update(kind=kind, role=role, family=parts[0] if len(parts) > 1 else "")
    elif p.suffix == ".eldrum":
        r.update(kind="drumset", role="drumset", family=parts[1])
    elif p.suffix == ".elmulti":
        r.update(kind="multi", role=parts[1].split("-", 1)[-1].lower(), family=parts[2] if len(parts) > 3 else "")
    elif top.startswith("3-"):
        cat = parts[1]
        if cat == "1-Drum hits":
            r.update(kind="oneshot", role=DRUM_ROLES.get(parts[2], "perc"), family=parts[3] if len(parts) > 4 else "")
        elif cat == "2-Tonal":
            r.update(kind="tonal", role=TONAL_ROLES.get(parts[2], parts[2].lower()), family=parts[3] if len(parts) > 4 else "")
        elif cat == "3-Textures":
            r.update(kind="texture", role="tex", family=parts[2])
        elif cat == "4-FX":
            r.update(kind="fx", role="fx", family=parts[2])
        else:
            r.update(kind="other", role=cat)
    elif top.startswith("1-") or top.startswith("2-"):
        r.update(kind="zone", role="zone", family=parts[1] if len(parts) > 2 else "")
    else:
        r.update(kind="other", role=top)
    if p.suffix.lower() == ".wav":
        h = header(p)
        if h:
            r.update(seconds=f"{h[0]:.3f}", channels=h[1], rate=h[2], bits=h[3])
    if r["role"] == "hat":
        n = p.stem.upper()
        r["role"] = "openhat" if n.startswith("OH") or "OPEN" in n else "closedhat" if n.startswith(("CH", "HH")) else "hat"
    m = KEY_RE.search(p.stem.replace("_", " "))
    if r["kind"] in ("tonal", "texture", "fx") and m:
        r["key_name"] = m.group(0).strip()
    b = re.search(r"(\d{2,3}) ?bpm", p.stem, re.I)
    if b:
        r["bpm"] = b.group(1)
    if r["kind"] == "tonal" and r["role"] in ("bass", "lead", "chord", "pad", "drone") and p.suffix.lower() == ".wav":
        hz = f0(p)
        if hz:
            r.update(f0_hz=f"{hz:.1f}", note=note(hz))
    rows.append(r)

OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(len(rows), "rows ->", OUT)
