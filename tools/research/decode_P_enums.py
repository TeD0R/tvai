"""Agent P: decode enumerated parameter storage by pairing factory presets with kit nodes (2026-11-02).

Usage (read only, no project opened with rocksdict):
  vendor/rocksdb/.venv/bin/python -I tools/research/decode_P_enums.py [out.json]
Input: /tmp/claude-1000/decode-K/data.pkl (agent K loader output), factory presets read from the pickle.

Index rules used (checked by decode_P_check_rules.py before this script was trusted):
  Single Player X04: index = position in the gen_oneshot_* list, from gen_oneshot_overdrive (pos 15) on.
  Multi Player X04: index = 65 + position in the 60-key gen_multi_* list (poly_mode first).
  Subtracks X04: voice k block at 139 + 54 k, index = block + position in the 54-key gen_drum_voice0_* list.
  FX LFO nodes X01 (LFO 1) and X02 (LFO 2): index = position in the top-level lfo<N>_* list of the preset
  (speed 0, multiplier 1, destination 2, depth 3, then the rest in file order).
Pairing: a node is paired with the preset of its machine class that shares the most distinctive numeric
  values at the index rule, with no more than 10 % conflicting values among the shared ones and at least
  5 equal values. Enumeration keys are left out of the pairing fingerprint. FX LFO nodes are paired through
  the same (copy, kit, track) X04 node.
"""
import sys, os, json
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_P_common import load, f32, distinct, preset_class

ENUM_KEYS = {
    "filter_type", "amp_mode", "lfo1_wave", "lfo2_wave", "lfo1_trig_mode", "lfo2_trig_mode",
    "lfo1_destination", "lfo2_destination", "mod_env_destination", "playmode", "play_mode",
    "poly_mode", "note_priority", "reuse_voices", "velocity_curve", "filter_routing",
    "filter_key_tracking", "filter_env_key_track", "loop_behavior", "octave", "sample_slot",
    "filter_env_reset", "amp_env_reset", "mod_env_reset", "filter_env_reset",
    "lfo1_waveform", "lfo2_waveform", "lfo1_trig_mode", "lfo2_trig_mode",
}
SP_LIST = None  # filled from presets


def enum_key(k):
    """Return the short name after the prefix, or None."""
    return k


def kv_list(preset):
    return preset["kv"]


def sp_map(kv):
    """gen_oneshot list in file order -> {short name: index} for pos >= 15."""
    names = [k for k, _ in kv if k.startswith("gen_oneshot_")]
    out = {}
    for pos, k in enumerate(names):
        if pos >= 15:
            out[k[len("gen_oneshot_"):]] = pos
    return out, names


def multi_map(kv):
    names = [k for k, _ in kv if k.startswith("gen_multi_")]
    return {k[len("gen_multi_"):]: 65 + pos for pos, k in enumerate(names)}, names


def drum_map(kv, voice):
    p = "gen_drum_voice%d_" % voice
    names = [k for k, _ in kv if k.startswith(p)]
    return {k[len(p):]: 139 + 54 * voice + pos for pos, k in enumerate(names)}, names


def fx_lfo_map(kv, lfo):
    names = [k for k, _ in kv if k.startswith("lfo%d_" % lfo)]
    return {k[len("lfo%d_" % lfo):]: pos for pos, k in enumerate(names)}


def fingerprint(machine, kv):
    """Index -> string value for numeric, non-enum keys (pairing key)."""
    fp = {}
    if machine == 0:
        m, _ = sp_map(kv)
        for k, v in kv:
            if k.startswith("gen_oneshot_"):
                s = k[len("gen_oneshot_"):]
                if s in m and s not in ENUM_KEYS and f32(v) is not None:
                    fp[m[s]] = v
    elif machine == 1:
        m, _ = multi_map(kv)
        for k, v in kv:
            if k.startswith("gen_multi_"):
                s = k[len("gen_multi_"):]
                if s in m and s not in ENUM_KEYS and f32(v) is not None:
                    fp[m[s]] = v
    elif machine == 2:
        for voice in range(8):
            m, _ = drum_map(kv, voice)
            for k, v in kv:
                p = "gen_drum_voice%d_" % voice
                if k.startswith(p):
                    s = k[len(p):]
                    if s in m and s not in ENUM_KEYS and f32(v) is not None:
                        fp[m[s]] = v
    return fp


def fp_score(par, fp):
    eq = diff = 0
    for idx, v in fp.items():
        x = par.get(idx)
        if x is None or not distinct(f32(v)):
            continue
        if x == f32(v):
            eq += 1
        else:
            diff += 1
    return eq, diff


def sig(par):
    """Content signature of a node: identical nodes in backup copies count as one unit."""
    import hashlib
    return hashlib.md5(repr(sorted(par.items())).encode()).hexdigest()[:12]


def pair_all(nodes, presets):
    """Pair (copy, kit, track) X04 nodes with presets. Returns list of dicts."""
    by_machine = {m: {n: kv["kv"] for n, kv in presets.items() if preset_class(kv["kv"]) == m} for m in (0, 1, 2)}
    fps = {m: {n: fingerprint(m, kv) for n, kv in by_machine[m].items()} for m in by_machine}
    pairs = []
    for copy, kn in nodes.items():
        for (kit, node), par in kn.items():
            if node % 100 != 4 or node // 100 > 8:
                continue
            m = par.get(0)
            if m not in (0.0, 1.0, 2.0):
                continue
            m = int(m)
            best = None
            for name, fp in fps[m].items():
                eq, diff = fp_score(par, fp)
                if eq < 5 or diff > 0.1 * eq:
                    continue
                if best is None or eq > best[0]:
                    best = (eq, diff, name)
            if best:
                pairs.append({"copy": copy, "kit": kit, "track": node // 100, "machine": m,
                              "preset": best[2], "eq": best[0], "diff": best[1], "par": par})
    return pairs, by_machine


def observe(pairs, presets, by_machine):
    """Yield observations: dict(enum, machine, string, value, idx, unit, preset)."""
    obs = []
    for p in pairs:
        m = p["machine"]
        kv = by_machine[m][p["preset"]]
        d = dict(kv)
        par = p["par"]
        unit = (sig(par),)
        if m == 0:
            maps, _ = sp_map(kv)
            targets = {"lfo1_wave": "lfo1_wave", "lfo1_trig_mode": "lfo1_trig_mode", "lfo1_destination": "lfo1_destination",
                       "lfo2_wave": "lfo2_wave", "lfo2_trig_mode": "lfo2_trig_mode", "lfo2_destination": "lfo2_destination",
                       "filter_type": "filter_type", "amp_mode": "amp_mode", "mod_env_destination": "mod_env_destination"}
            for enum, s in targets.items():
                key = "gen_oneshot_" + s
                if key in d and s in maps:
                    obs.append(dict(enum=enum, machine="SP", string=d[key], idx=maps[s], value=par.get(maps[s]), unit=unit + (0,), preset=p["preset"]))
            # play mode sits before overdrive, so the positional rule does not cover it: index 9 (manual map, agent K)
            if "gen_oneshot_playmode" in d:
                obs.append(dict(enum="play_mode", machine="SP", string=d["gen_oneshot_playmode"], idx=9, value=par.get(9), unit=unit + (0,), preset=p["preset"]))
        elif m == 1:
            maps, _ = multi_map(kv)
            for enum in ("lfo1_wave", "lfo1_trig_mode", "lfo1_destination", "lfo2_wave", "lfo2_trig_mode", "lfo2_destination",
                         "filter_type", "amp_mode", "mod_env_destination"):
                key = "gen_multi_" + enum
                if key in d and enum in maps:
                    obs.append(dict(enum=enum, machine="Multi", string=d[key], idx=maps[enum], value=par.get(maps[enum]), unit=unit + (0,), preset=p["preset"]))
        elif m == 2:
            for voice in range(8):
                maps, _ = drum_map(kv, voice)
                for enum in ("lfo1_wave", "lfo1_trig_mode", "lfo1_destination", "lfo2_wave", "lfo2_trig_mode", "lfo2_destination",
                             "filter_type", "amp_mode", "mod_env_destination", "play_mode"):
                    key = "gen_drum_voice%d_%s" % (voice, enum)
                    if key in d and enum in maps:
                        obs.append(dict(enum=enum, machine="Sub", string=d[key], idx=maps[enum], value=par.get(maps[enum]), unit=unit + (voice,), preset=p["preset"]))
    return obs


def fx_observations(nodes, pairs):
    """FX LFO nodes X01 (LFO 1) and X02 (LFO 2), paired through the track's X04 pair."""
    obs = []
    keyed = {(p["copy"], p["kit"], p["track"]): p for p in pairs}
    for (copy, kit, track), p in keyed.items():
        for lfo, suffix in ((1, 1), (2, 2)):
            par = nodes[copy].get((kit, track * 100 + suffix))
            if par is None:
                continue
            obs.append((lfo, p, par))
    return obs


def fx_obs_rows(nodes, pairs, presets, by_machine):
    rows = []
    for lfo, p, par in fx_observations(nodes, pairs):
        kv = by_machine[p["machine"]][p["preset"]]
        d = dict(kv)
        ks = [k for k, _ in kv]
        names = [k for k in ks if k.startswith("lfo%d_" % lfo)]
        mp = {k[len("lfo%d_" % lfo):]: pos for pos, k in enumerate(names)}
        for enum in ("waveform", "trig_mode", "destination"):
            key = "lfo%d_%s" % (lfo, enum)
            if key in d:
                rows.append(dict(enum="lfo_%s" % enum, machine="FX_LFO%d" % lfo, string=d[key], idx=mp[enum],
                                 value=par.get(mp[enum]), unit=(sig(par), "lfo%d" % lfo), preset=p["preset"]))
        # sanity: numeric keys of the same LFO
        for enum in ("multiplier", "depth", "speed"):
            key = "lfo%d_%s" % (lfo, enum)
            if key in d and f32(d[key]) is not None:
                rows.append(dict(enum="check_%s" % enum, machine="FX_LFO%d" % lfo, string=d[key], idx=mp[enum],
                                 value=par.get(mp[enum]), unit=(sig(par), "lfo%d" % lfo), preset=p["preset"]))
    return rows


def main():
    nodes, presets = load()
    pairs, by_machine = pair_all(nodes, presets)
    print("paired X04 nodes:", len(pairs), "distinct presets:", len({p["preset"] for p in pairs}))
    print("paired by machine:", dict(Counter(p["machine"] for p in pairs)))
    obs = observe(pairs, presets, by_machine) + fx_obs_rows(nodes, pairs, presets, by_machine)
    out = obs
    json.dump(out, open(sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-1000/decode-P/obs.json", "w"), default=str)
    print("observations:", len(out))


if __name__ == "__main__":
    main()
