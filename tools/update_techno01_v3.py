"""AI TECHNO 01 V3 (2026-11-01): the v2 changes again, on the copy the Tonverk saved, plus the bass bus.

Usage: vendor/rocksdb/.venv/bin/python tools/update_techno01_v3.py <device-saved local copy> <new local dir> <subtracks template copy>

Why again: v2 was copied over the card folder while the Tonverk still held v1 in memory. The user's SAVE wrote
v1 (with their edits) back over it (manual p. 33-34: SAVE writes the active project; RELOAD re-reads the card).
So V3 goes to the card as a NEW project folder, which the user must LOAD.

On top of the v2 changes (tools/update_techno01.py), all decoded from the device-made project FITTING SILICA:
1. The mix compressor the user tuned in kit 5 (A06) goes to every kit (node 1604, parameters 0 and 21 to 27).
2. T5 bass routed to BUS 2: node 507 index 1 = 4 (ROUT list MIX AB, OUT CD, OUT EF, BUS 1 to 4), index 3 = -6
   (the device writes -6 there whenever the node exists).
3. BUS 2 (T10) FX1 = compressor (node 1004 index 0 = 3) with SCS = TRK1 (node 1011 index 0 = 1, MAIN = 0).
   Compressor settings stay at the device defaults, as in the decode project.
4. A04 (kit 3): T6 chord SND2 = 40 (node 607 index 6 = 40/127), a dub echo on every stab of the break,
   assuming Send 2 is a delay (the handbook layout; the default send machines are not decoded).
5. Long samples on their own track length (see long_samples): A06 pad, the texture in A01, A02 and A08, the A05 riser.
Kept from the device copy: every user edit (kit 2 T1 LEV 98, the T5 trig on A01 step 1, the active pattern).
Not written (encoding unknown): choke groups (needed to cut the open hat with the closed hat), p-locks.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import Project, clone_project  # noqa: E402
from update_techno01 import apply, set_seq_length, subtracks_node  # noqa: E402

ROUT_BUS2 = 4
COMPRESSOR_BUS_MIX = 3
SCS_TRK1 = 1
CHORD_SND2_A04 = 40


def long_samples(p):
    """Long samples on their own track length, so a trig every bar no longer restarts them (measured 2026-11-01:
    Tendril Am 18.5 s, Empty Factory 17.0 s, FX Cinematic 8.0 s; one bar at 128 BPM is 1.875 s).
    A06 pad: 64 steps, as in A04. Texture in A01, A02, A08: 128 steps (15 s). A05 riser: 128 steps (the whole
    8-bar build), one trig on step 61, so its 8.0 s end on the drop: (128 - 60) steps x 0.1172 s = 7.97 s."""
    for pat, track, steps, step in [(5, 7, 64, 1), (0, 8, 128, 1), (1, 8, 128, 1), (7, 8, 128, 1), (4, 8, 128, 61)]:
        sid = pat * 16 + track - 1
        p.clear_events(sid)
        set_seq_length(p, pat, track, steps)
        p.add_note(pat, track, step, 60)


def main():
    src, dest, tmpl = sys.argv[1:4]
    sub_node = subtracks_node(tmpl)
    d = clone_project(src, dest)
    with Project(d) as p:
        used = apply(p, sub_node, compressor_kit=5)
        for kit in range(8):
            p.set_param(kit, 507, 1, ROUT_BUS2)
            p.set_param(kit, 507, 3, -6)
            p.set_param(kit, 1004, 0, COMPRESSOR_BUS_MIX)
            p.set_param(kit, 1011, 0, SCS_TRK1)
        p.set_param(3, 607, 3, -6)
        p.set_param(3, 607, 6, CHORD_SND2_A04 / 127)
        long_samples(p)
    print("written", d, "mapping samples", used)


if __name__ == "__main__":
    main()
