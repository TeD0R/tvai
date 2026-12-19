"""Review one pattern made on the device: what to check before arranging it, with the technique behind each point.

    vendor/rocksdb/.venv/bin/python tools/pattern_review.py <backup copy> [--pattern A01] [--out review.md]

Reads the pattern (tools/tvproj_pattern.py) and its kit, and checks it against the project's own rules and
targets. Each point names its source, so it teaches the device technique, not only the verdict:
- the user's project defaults (memory note tonverk-project-defaults, CLAUDE.md "AI_TECHNO_DEMO"): kick alone on
  its track, a bus compressor keyed by the kick on the bass bus with MIX raised, the user's mix compressor, CHANGE;
- docs/dub-techno-musicology.md: kick and bass dry (no sends), ghost hats 16 to 40 velocity units under the main
  hits, echo on chords not on the low end;
- the manual: the sidechain listens to a whole track (p. 99 to 103), choke groups for open and closed hats (p. 50).
It changes nothing. When the card is mounted, `python3 tools/tvproj_render.py` can add an offline render with
kick-against-bass and masking numbers; it needs the card's samples, so it is not run from here.
"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tvproj_pattern as tp  # noqa: E402
from tvproj import PACKED_FROM, SUBTRACK_NOTES  # noqa: E402

USER_MIX = {"SCF": -14, "THR": 91, "RAT": 1.5, "ATK": 28, "REL": 31, "MIX": 127}  # tonverk-project-defaults
RATIOS = [1.5, 2.0, 3.0, 4.0, 6.0, 8.0, 16.0, 20.0]
COMP = ["SCF", "THR", "RAT", "ATK", "REL", "MUP", "MIX"]
HAT_ROLES = {"closedhat", "openhat", "cymbal", "shaker"}
HAT_RHYTHMS = {"offbeat", "sixteenths", "eighths", "syncopated"}


def comp_block(params, first):
    out = {}
    for i, name in enumerate(COMP):
        if first + i in params:
            v = params[first + i]
            out[name] = (RATIOS[round(v * 7)] if name == "RAT" else round(v * 127) - 64 if name == "SCF"
                         else round(v * 127))
    return out


def is_kick(t):
    return t.get("role") == "kick" or (t.get("role") in ("drums", "unknown") and t.get("rhythm") == "four on the floor")


def review(p, i):
    s = tp.summarise(p, i)
    tracks = {t["n"]: t for t in s["tracks"]}
    play = [t for t in s["tracks"] if t["trigs"] and t["n"] <= 8]
    notes = []

    def add(kind, text, source):
        notes.append((kind, text, source))

    # 1. Kick on its own track.
    kick_tracks = [t for t in play if is_kick(t)]
    kick_voices = [(t, v) for t in play for v in t.get("voices", []) if v["trigs"] and
                   (v.get("role") == "kick" or v.get("rhythm") == "four on the floor")]
    if kick_tracks and all(not t.get("voices") or len([v for v in t["voices"] if v["trigs"]]) == 1 for t in kick_tracks):
        k = kick_tracks[0]
        add("ok", f"The kick plays alone on T{k['n']}, so a bus compressor can key on TRK{k['n']} without other drums "
                  "pumping the bass.", "user default: kick alone on its track; manual p. 99 to 103 (SCS listens to a whole track)")
    elif kick_voices:
        t, v = kick_voices[0]
        others = [x["note"] for x in t["voices"] if x["trigs"] and x is not v]
        add("change", f"The kick-like voice (note {v['note']}, {v['rhythm']}) shares T{t['n']} with notes {others}. "
                      f"A sidechain keyed on TRK{t['n']} would duck on those hits too. Move the kick to its own track "
                      "(Single Player) if you want the bass to pump with the kick only.",
            "user default: kick alone on T1; manual p. 99 to 103")
    else:
        add("check", "No track reads as a kick (no kick sample name and no four-on-the-floor part). If the pattern "
                     "has a kick, the sidechain advice below cannot name its track.", "tvai pattern roles")
    kick_n = kick_tracks[0]["n"] if kick_tracks else (kick_voices[0][0]["n"] if kick_voices else None)

    # 2. Bass routing and sidechain.
    bass = [t for t in play if t.get("role") == "bass"]
    for b in bass:
        rout = b.get("rout", "MIX AB")
        if not rout.startswith("BUS"):
            add("change", f"T{b['n']} (bass) goes straight to {rout}. Route it to a bus (TRACK > ROUT) and put a "
                          f"compressor there keyed by TRK{kick_n or 1}, so the kick gets room.",
                "user default: one bus for the bass sidechain")
            continue
        bus = int(rout.split()[1])
        node = (8 + bus) * 100
        fx = p.node_params(i, node + 4)
        scs = p.node_params(i, node + 11)
        if int(fx.get(0, -1)) != 3:
            add("change", f"T{b['n']} (bass) is on {rout}, but that bus has no compressor in FX1. Put one there with "
                          f"SCS TRK{kick_n or 1}.", "user default; docs/tonverk-project-format.md (bus FX1 node X04)")
            continue
        c = comp_block(fx, 14)
        src = int(scs.get(0, 0)) if scs else 0
        mix = c.get("MIX", 0)
        txt = f"{rout} compressor: THR {c.get('THR')}, RAT {c.get('RAT')}, MIX {mix}, SCS {'MAIN' if src == 0 else f'TRK{src}'}."
        if mix == 0:
            add("change", txt + " MIX is 0, so the compressor does nothing yet; raise MIX (60 worked in AI_TECHNO_DEMO).",
                "user default: a bus compressor's MIX starts at 0 %")
        elif kick_n and src != kick_n:
            add("change", txt + f" The sidechain listens to {'the bus itself' if src == 0 else f'TRK{src}'}, not the kick on TRK{kick_n}.",
                "user default: bass bus keyed by the kick")
        else:
            add("ok", txt + " The bass ducks under the kick.", "user default")
    if not bass:
        add("check", "No track reads as a bass. If the bass is on a synth machine (Grainer, Wavefinder) or a drum "
                     "voice, the sidechain check above could not find it.", "tvai pattern roles")

    # 3. Kick and bass dry.
    for t in kick_tracks + bass:
        wet = {k: v for k, v in t.get("sends", {}).items() if v}
        if wet:
            add("change", f"T{t['n']} ({t['role']}) sends to {', '.join(f'SND{k} {v}' for k, v in wet.items())}. Dub "
                          "techno keeps the kick and bass dry; the echo and reverb belong on chords and stabs.",
                "docs/dub-techno-musicology.md: kick dry, no send (C, 1b); kick and bass dry (D, b)")

    # 4. Hats: ghost velocities and choke.
    for t in play:
        groups = []
        if t.get("voices"):
            groups = [(f"T{t['n']} note {v['note']}", [x for x in t["trigs"] if x[1] == v["note"]])
                      for v in t["voices"] if v["trigs"] and (v.get("role") in HAT_ROLES or
                                                              (v.get("role") == "unknown" and v.get("rhythm") in HAT_RHYTHMS))]
        elif t.get("role") in HAT_ROLES:
            groups = [(f"T{t['n']}", t["trigs"])]
        for name, trigs in groups:
            vels = sorted({x[2] for x in trigs})
            if len(trigs) >= 4 and len(vels) == 1:
                add("idea", f"{name} plays {len(trigs)} hits, all at one velocity. Ghost hits 16 to 40 units "
                            "under the main ones (hold the trig, VEL on the TRIG page) make the groove breathe.",
                    "docs/dub-techno-musicology.md (A, 2b)")
        if t.get("machine") == "Subtracks" and t.get("voices"):
            roles = {v.get("role") for v in t["voices"] if v["trigs"]}
            if {"closedhat", "openhat"} <= roles and not t.get("choke", {}).get("a") and not t.get("choke", {}).get("b"):
                add("idea", f"T{t['n']} plays a closed and an open hat without a choke group. Put both in group A "
                            "(TRACK SETUP on the Subtracks track), so the closed hat cuts the open one like on a real kit.",
                    "manual p. 50 (choke groups)")

    # 4b. Trigs on subtracks with no sample.
    for t in play:
        empty = [v for v in t.get("voices", []) if v.get("empty_zone") and v["trigs"]]
        subs = [v for v in empty if v["note"] in SUBTRACK_NOTES]
        other = [v for v in empty if v["note"] not in SUBTRACK_NOTES]
        if subs:
            add("check", f"T{t['n']} plays {sum(v['trigs'] for v in subs)} trigs on subtracks "
                         f"{', '.join(str(SUBTRACK_NOTES.index(v['note']) + 1) for v in subs)} (notes "
                         f"{', '.join(str(v['note']) for v in subs)}), which have no sample in {t.get('sound') or 'its drum set'}. "
                         "Press those [SUBTRACKS] keys: if they are silent, load a sample ([FUNC] + [SUBTRACKS]) or clear the trigs.",
                "manual A.2.3 p. 88 (one sample per subtrack)")
        if other:
            add("check", f"T{t['n']} plays {sum(v['trigs'] for v in other)} trigs on notes "
                         f"{', '.join(str(v['note']) for v in other)}, which are not subtrack notes (60 62 64 65 67 69 71 72), "
                         "so no sample answers them. Clear them or move them to a subtrack.",
                "manual 8.4 p. 30 (subtrack notes 60 to 72); docs/device-tests.md part E, step 2 (untested)")

    # 5. Mix compressor.
    mixc = p.node_params(i, 1604)
    if int(mixc.get(0, -1)) == 3:
        c = comp_block(mixc, 21)
        diff = {k: (c[k], v) for k, v in USER_MIX.items() if k in c and c[k] != v}  # unset = device default
        add("ok" if not diff else "check",
            "Mix compressor on T16: " + ", ".join(f"{k} {v}" for k, v in c.items()) +
            ("" if not diff else ". Differs from your usual values (fine if you chose it by ear): " + ", ".join(f"{k} {a} (usual {b})" for k, (a, b) in diff.items())),
            "user default: mix compressor values (2026-11-01)")
    else:
        add("idea", "No compressor in the mix FX slot (T16). Your usual one: SCF -14, THR 91, RAT 1.50, ATK 28, REL 31, MIX 127.",
            "user default: mix compressor")

    # 6. Pattern settings.
    if s["change"] and s["change"] != 64:
        add("check", f"CHANGE is {s['change']} steps (your default is 64 for live pattern changes). The arrangement "
                     "page sets CHANGE per section anyway.", "user default: CHANGE 64")
    lengths = sorted({t["length"] for t in play if t["length"]})
    if len(lengths) > 1:
        add("ok", f"Track lengths {lengths} steps: the longer tracks cycle over several bars, which keeps a loop "
                  "from sounding like a loop.", "manual 10.9 (track length, page mode Track)")
    return s, notes


def to_markdown(s, notes, name):
    icon = {"change": "Change", "idea": "Idea", "check": "Check", "ok": "OK"}
    out = [f"# Pattern review: {name} {s['pattern']}", "",
           f"{s['bpm']:g} BPM, {s['steps']} steps, CHANGE {s['change']}.", ""]
    if s.get("signal_flow_version", 0) >= PACKED_FROM:
        out += [f"Saved on OS 1.5.0 (project layout {s['signal_flow_version']}). Decoded for this layout: machines, "
                "drum sets, samples, trigs and their velocities. Carried over from OS 1.4.1 and NOT confirmed: the "
                "positions of LEV, ROUT, sends, choke and compressor values, and velocity locks. Read those on the "
                "device before acting on a note about them.", ""]
    out += ["| Track | Machine | Sound | Role | Rhythm | Trigs |",
           "|---|---|---|---|---|---|"]
    for t in s["tracks"]:
        if not t["trigs"]:
            continue
        snd = (t.get("sound") or "").rsplit("/", 1)[-1]
        out.append(f"| T{t['n']} | {t.get('machine', '')} | {snd} | {t.get('role', '')} | {t.get('rhythm', '')} | {len(t['trigs'])} |")
    out += [""]
    for kind in ("change", "idea", "check", "ok"):
        items = [n for n in notes if n[0] == kind]
        if items:
            out += [f"## {icon[kind]}", ""] + [f"- {text} (Source: {src}.)" for _, text, src in items] + [""]
    out += ["Not checked here: how it sounds. With the card mounted, `python3 tools/tvproj_render.py <copy> <dir>` "
            "renders the trigs offline (no filters, envelopes or FX) and measures kick against bass and masking."]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("src", help="LOCAL backup of the project")
    ap.add_argument("--pattern", default="A01")
    ap.add_argument("--out", help="write the review here (default: print)")
    a = ap.parse_args()
    p, tmp = tp.open_copy(a.src)
    try:
        s, notes = review(p, tp.pattern_index(a.pattern))
    finally:
        p.close()
        shutil.rmtree(tmp)
    text = to_markdown(s, notes, Path(a.src).name)
    if a.out:
        Path(a.out).write_text(text)
        print(f"written {a.out}: {sum(1 for n in notes if n[0] == 'change')} changes, "
              f"{sum(1 for n in notes if n[0] == 'idea')} ideas, {sum(1 for n in notes if n[0] == 'check')} checks")
    else:
        print(text)


if __name__ == "__main__":
    main()
