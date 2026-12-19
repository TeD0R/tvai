"""Label LoRA training clips with ACE-Step's own LM and write the dataset JSON Side-Step reads. Written 2026-11-06.

B9 in docs/song-generation-reference.md. Side-Step's AI captions need Gemini, OpenAI (both would upload the user's
music) or a local model download; ACE-Step's dataset builder already labels a clip from its own audio codes
(acestep/training/dataset_builder_modules/label_single.py: understand_audio_from_codes gives caption, genres, BPM,
key, time signature, vocal language and lyrics) with the LMs installed here. Its JSON is the "full ACE-Step format"
of Side-Step's Dataset Preparation doc.

What this adds on top:
- every clip is first marked as having vocals, so the LM's lyrics are kept (the builder writes "[Instrumental]" for
  every clip marked instrumental, which is its default); afterwards a clip whose LM lyrics are empty or say
  "[Instrumental]" is marked instrumental again;
- BPM comes from metadata.csv in the audio folder when it is there (tools/lora/make_house_set.py, dee-jay's grid);
- the trigger tag (--tag, default tvhouse) is prepended to every caption; genre_ratio is 0 (captions only);
- labels.jsonl next to the JSON gets one line per clip as it is labelled, so a crash leaves the finished part;
- a rerun restores the good labels from labels.jsonl and labels only the rest (a CUDA out-of-memory run on
  2026-11-06 failed clips 26 on while another program held about 1 GB of the GPU);
- the dataset JSON is written only when every clip has a label; otherwise the run exits 1 and names the missing
  clips, so run_house.sh never preprocesses or trains on a set with empty captions.

Run with ACE-Step's venv and cwd = vendor/ACE-Step-1.5 (the GPU must be free):
    ../../tools/lora/label_dataset.py is run as
    .venv/bin/python /mnt/Storage/tonverk-ai/tools/lora/label_dataset.py <audio dir> <dataset.json> [--lm ...]
"""
import argparse, json, os, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def finish(sample_dicts, tag):
    """Post-process builder samples (dicts): instrumental flag from the LM lyrics, the trigger tag."""
    out = []
    for s in sample_dicts:
        s = dict(s)
        lyr = (s.get("lyrics") or "").strip()
        if not lyr or "[instrumental]" in lyr.lower():
            s["is_instrumental"], s["lyrics"], s["language"] = True, "[Instrumental]", "unknown"
        else:
            s["is_instrumental"] = False
        s["custom_tag"] = tag
        out.append(s)
    return out


KEEP = ("id", "audio_path")  # this run's values; everything else comes from the earlier label


def restore(samples, records):
    """Copy the last good label per filename from labels.jsonl records onto scanned samples. Returns the count."""
    good = {}
    for r in records:
        if str(r.get("status", "")).startswith("\u2705") and r.get("caption"):
            good[r["filename"]] = r
    n = 0
    for s in samples:
        r = good.get(s.filename)
        if not r:
            continue
        for k, v in r.items():
            if k != "status" and k not in KEEP and hasattr(s, k):
                setattr(s, k, v)
        s.labeled = True
        n += 1
    return n


def missing(samples):
    """Filenames of samples without a label or a caption."""
    return [s.filename for s in samples if not s.labeled or not s.caption]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("audio_dir")
    ap.add_argument("dataset_json")
    ap.add_argument("--lm", default="acestep-5Hz-lm-1.7B")
    ap.add_argument("--model", default="acestep-v15-sft")
    ap.add_argument("--tag", default="tvhouse")
    o = ap.parse_args()

    sys.path.insert(0, str(Path.cwd()))
    from acestep.training import path_safety
    path_safety.set_safe_root(str(ROOT))
    from acestep.handler import AceStepHandler
    from acestep.llm_inference import LLMHandler
    from acestep.training.dataset_builder import DatasetBuilder

    dit = AceStepHandler()
    msg, ok = dit.initialize_service(project_root=str(Path.cwd()), config_path=o.model, device="cuda",
                                     offload_to_cpu=True, offload_dit_to_cpu=True)
    print("DiT:", msg.splitlines()[0] if msg else ok, flush=True)
    if not ok:
        raise SystemExit("DiT init failed")
    llm = LLMHandler()
    msg, ok = llm.initialize(checkpoint_dir=str(Path.cwd() / "checkpoints"), lm_model_path=o.lm, backend="pt",
                             device="cuda", offload_to_cpu=True, dtype=None)
    print("LM:", str(msg).splitlines()[0] if msg else ok, flush=True)
    if not ok:
        raise SystemExit("LM init failed")

    b = DatasetBuilder()
    samples, msg = b.scan_directory(str(Path(o.audio_dir).resolve()))
    print(msg, flush=True)
    for s in b.samples:
        s.is_instrumental = False
    log = Path(o.dataset_json).with_name("labels.jsonl")
    log.parent.mkdir(parents=True, exist_ok=True)
    if log.exists():
        recs = [json.loads(l) for l in log.read_text().splitlines() if l.strip()]
        print(f"tvai: restored {restore(b.samples, recs)} labels from {log.name}", flush=True)

    def done(i, sample, status):
        with open(log, "a") as fh:
            fh.write(json.dumps({"status": status, **sample.to_dict()}, ensure_ascii=False) + "\n")
        print(f"[{i + 1}/{len(b.samples)}] {status}", flush=True)

    print(b.label_all_samples(dit, llm, only_unlabeled=True, sample_labeled_callback=done)[1], flush=True)
    gone = missing(b.samples)
    if gone:
        raise SystemExit(f"tvai: {len(gone)} clips have no label, dataset not written; rerun to label them: "
                         + ", ".join(gone))
    b.metadata.custom_tag, b.metadata.tag_position, b.metadata.genre_ratio = o.tag, "prepend", 0
    b.metadata.all_instrumental = False
    print(b.save_dataset(str(Path(o.dataset_json).resolve()), dataset_name=Path(o.dataset_json).stem), flush=True)
    d = json.loads(Path(o.dataset_json).read_text())
    d["samples"] = finish(d["samples"], o.tag)
    Path(o.dataset_json).write_text(json.dumps(d, indent=2, ensure_ascii=False))
    n_voc = sum(not s["is_instrumental"] for s in d["samples"])
    n_cap = sum(bool(s.get("caption")) for s in d["samples"])
    print(f"tvai: {len(d['samples'])} samples, {n_cap} with a caption, {n_voc} with vocals", flush=True)


if __name__ == "__main__":
    main()
