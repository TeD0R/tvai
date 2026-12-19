#!/usr/bin/env python3
"""Which block devices `find_card()` accepts as the Tonverk card, on synthetic lsblk trees.

    python3 tests/check_find_card.py

The Tonverk in USB DISK MODE (Elektron vendor id 1935, exFAT) and the card in a card reader
(exFAT, label Tonverk; user decision 2026-11-05) are accepted; anything else is not. The folder
check (User/ and Elektron/) for the reader route runs on a temporary folder. Nothing is mounted.
"""
import sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tvai  # noqa: E402

COUNT = {"PASS": 0, "FAIL": 0}


def check(ok, text):
    COUNT["PASS" if ok else "FAIL"] += 1
    print(("PASS " if ok else "FAIL ") + text)


def tree(*parts):
    return {"blockdevices": [{"path": "/dev/sdx", "fstype": None, "label": None, "mountpoint": None,
                              "children": list(parts)}]}


def vol(path, fstype="exfat", label=None, mnt=None):
    return {"path": path, "fstype": fstype, "label": label, "mountpoint": mnt}


VENDOR = {"/dev/sda": tvai.ELEKTRON_VID, "/dev/sdb1": "05e3", "/dev/sdc1": "0781"}
vendor_of = VENDOR.get

c = tvai.card_candidates(tree(vol("/dev/sda")), vendor_of)
check([(v["path"], via) for v, via in c] == [("/dev/sda", "tonverk")], "Tonverk disk mode (vendor 1935, exFAT) accepted")
c = tvai.card_candidates(tree(vol("/dev/sdb1", label="Tonverk", mnt="/run/media/USER/Tonverk")), vendor_of)
check([(v["path"], via) for v, via in c] == [("/dev/sdb1", "reader")], "card reader, exFAT labelled Tonverk, accepted")
c = tvai.card_candidates(tree(vol("/dev/sdc1", label="USBSTICK")), vendor_of)
check(c == [], "other exFAT stick (label USBSTICK) refused")
c = tvai.card_candidates(tree(vol("/dev/sdc1", fstype="vfat", label="Tonverk")), vendor_of)
check(c == [], "FAT32 volume labelled Tonverk refused (the card is exFAT)")
c = tvai.card_candidates(tree(vol("/dev/sdb1", label="tonverk")), vendor_of)
check(c == [], "label match is exact (tonverk in lower case refused)")
c = tvai.card_candidates(tree(vol("/dev/sda"), vol("/dev/sdb1", label="Tonverk")), vendor_of)
check(len(c) == 2, "Tonverk and a reader card at once: both listed, so find_card stops with 'more than one'")
c = tvai.card_candidates(tree(vol("/dev/sda", fstype=None)), vendor_of)
check(c == [], "Tonverk outside disk mode (no filesystem, size 0) refused")

with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    (d / "User" / "Single Samples").mkdir(parents=True)
    has = bool(tvai.ci_child(d, "user") and tvai.ci_child(d, "elektron"))
    check(not has, "reader folder check: User/ without Elektron/ fails")
    (d / "Elektron").mkdir()
    has = bool(tvai.ci_child(d, "user") and tvai.ci_child(d, "elektron"))
    check(has and bool(tvai.samples_dir(d)), "reader folder check: User/Single Samples and Elektron/ pass")

print(f"total: {COUNT['PASS']} PASS, {COUNT['FAIL']} FAIL")
sys.exit(1 if COUNT["FAIL"] else 0)
