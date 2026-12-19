"""AI_TECHNO_DEMO (2026-11-01): the user's AI TECHNO 01 V4 as saved on the device, renamed, with these changes.

Usage: vendor/rocksdb/.venv/bin/python tools/ai_techno_demo.py <device-saved local copy> <new local dir>
Then: tools/tvproj_check.py <new local dir> <device-made copies> must PASS before the copy to the card.

1. CHANGE 64 steps on every pattern (user: 256 is too long for a sequential jump; the user had set A02 and A03
   to 64 and A01 to 71 on the device). Pattern transition back to Sequential (the device default and the only
   mode in which chains work, manual p. 38 to 39); the device copy had DirectJump.
2. A05 FX Cinematic on step 1 of a 64-step track (was step 61 of 128). Measured: it is a swell, not a riser,
   loudest at 1.6 s, -16 dB at 6.5 s, -35 dB at 8.0 s, so it fades out by the drop (64 steps = 7.5 s).
3. BUS 2 (T10) compressor made audible: the device default MIX is 0 % (user, 2026-11-01), so V3 and V4 ducked
   nothing. Values are the user's own tuned bus compressor (PRESUMABLE EQUIPMENTB kit 5 BUS 2, SCS MAIN there),
   keyed here by TRK1 (the kick). Bus compressor block, node 1004: 14 SCF, 15 THR, 16 RAT (n / 7, 0 = 1.50),
   17 ATK, 18 REL, 19 MUP, 20 MIX (preset order sidechain_filter, threshold, ratio, attack, release, makeup, mix).
Kept as the user set them: the mix compressor per kit (kit 3 and kit 5 retuned on the device), every trig.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tvproj import TICKS_PER_STEP, Project, clone_project, u32  # noqa: E402
from update_techno01 import set_seq_length  # noqa: E402

CHANGE_STEPS = 64
BUS_COMPRESSOR = 3  # FX machine id on bus and mix tracks (insert FX use 2)
BUS2_COMPRESSOR = {14: 0.4566929, 15: 0.36220473, 16: 0.0, 17: 0.03937008, 18: 0.08661418, 19: 0.07086614,
                   20: 0.47244096}
SCS_TRK1 = 1


def apply(p):
    for pat in range(8):
        md = "/project/data/patterns/%05d/data/metadata/data/" % pat
        p.put(md + "change_quantization", u32(CHANGE_STEPS * TICKS_PER_STEP))
    p.put("/project/data/ui_settings/data/pattern_transition/data/tag", b"Sequential")
    pat, track = 4, 8
    p.clear_events(pat * 16 + track - 1)
    set_seq_length(p, pat, track, 64)
    p.add_note(pat, track, 1, 60)
    for kit in range(8):
        p.set_param(kit, 1004, 0, BUS_COMPRESSOR)
        for i, v in BUS2_COMPRESSOR.items():
            p.set_param(kit, 1004, i, v)
        p.set_param(kit, 1011, 0, SCS_TRK1)


def main():
    src, dest = sys.argv[1:3]
    d = clone_project(src, dest)
    with Project(d) as p:
        apply(p)
    print("written", d)


if __name__ == "__main__":
    main()
