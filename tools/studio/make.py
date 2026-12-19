"""The Make panel's routes (docs/ui-plan.md, section 4): one form per generation command.

The argv is built here, from typed fields only, and every value is checked first: numbers and ranges, the key,
the preset and lyrics from the offered lists, and paths through guards.safe_path. A text value that starts with a
dash is refused, because the command would read it as an option. POST /api/make/check returns warnings about a
prompt or lyrics; they never block a run, the page asks first.

Decisions (2026-12-12, reversible): stems and vocal-chops take their scratch setting from where the song or stem
lies, because tvai reads its song log from TVAI_OUT; the checkbox does not apply to them. Kit file slots fill from
Kick down with no gap, because `tvai kit` takes files in subtrack order.
"""
import math
import re
from pathlib import Path

from . import guards

PRESET_DIR = "specs/song"
PRESET_DEFAULT = "specs/song/scout-turbo.toml"
LYRICS_DIR = "lyrics"
SOUND_EXT = (".wav", ".aif", ".aiff", ".flac", ".m4a", ".caf")
SEED_MAX = 2**31 - 1
BPM = (40, 240)
NAME = re.compile(r"[A-Za-z0-9_-]{1,40}")
KIT_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9 _-]{0,23}")
KEY = re.compile(r"([A-G])([#b]?) (major|minor)")
LANG = re.compile(r"[a-z]{2,8}")
KIT_SLOTS = 8

# the eight keywords every generative prompt carries (memory generative-prompt-keywords, 2026-11-05)
KEYWORDS = ("love", "organic sound", "orphic repetition", "timbre", "deep atmosphere", "sonic field",
            "integrated loudness", "noise spectre")
# sad moods are out of scope for every project (memory no-sad-music, 2026-11-05); the list is ours
SAD = re.compile(r"(?<!\w)(sad|sadness|melancholic|melancholy|mournful|mourning|longing|sorrow|sorrowful|grief|"
                 r"lonely|loneliness|wistful|heartbroken|tearful|despair)(?!\w)", re.IGNORECASE)
# stock endearments banned in lyrics (memory lyrics-banned-phrases, 2026-11-05); Latin and Arabic script
BANNED = ("habibi", "habibti", "habib albi", "ya habibi", "yalla habibi", "haleleypa", "albi", "qalbi", "galbi",
          "ya albi", "rouhi", "rohi", "ya rouhi", "omri", "ya omri", "hayati", "ya hayati", "ya ayni",
          "ya noor ayni", "noor el ain", "ya amar", "ya qamari", "yalla", "wallah",
          "حبيبي", "حبيبتي", "قلبي", "روحي", "عمري", "حياتي", "والله", "يلا")
BANNED_RE = [(p, re.compile(r"(?<!\w)" + re.escape(p) + r"(?!\w)", re.IGNORECASE)) for p in BANNED]
REVERB_OK = re.compile(r"\bdry\b|little reverb|short subtle room|short room", re.IGNORECASE)
TOKEN_LIMIT = 190          # about; ACE-Step cuts the DiT prompt at 256 tokens with the metas after it


class Form:
    """Reads the typed fields. Every problem is collected, then the request is refused with all of them."""

    def __init__(self, body):
        self.body = body
        self.problems = []

    def fail(self, msg):
        self.problems.append(msg)

    def text(self, key, label, required=False, limit=2000, default=""):
        v = self.body.get(key)
        v = "" if v is None else str(v).strip()
        if not v:
            if required:
                self.fail(f"{label}: give a value.")
            return default
        if v.startswith("-"):
            self.fail(f"{label} cannot start with a dash: the command would read it as an option.")
        if len(v) > limit or "\x00" in v:
            self.fail(f"{label} is too long or has a control character.")
        return v

    def number(self, key, label, lo, hi, default=None, integer=False, optional=False):
        raw = self.body.get(key)
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            if optional:
                return None
            if default is None:
                self.fail(f"{label}: give a number.")
                return None
            return default
        if isinstance(raw, bool):
            v = math.nan
        else:
            try:
                v = float(raw.strip() if isinstance(raw, str) else raw)
            except (TypeError, ValueError):
                v = math.nan
        if not math.isfinite(v) or (integer and not v.is_integer()) or not lo <= v <= hi:
            want = "a whole number" if integer else "a number"
            self.fail(f"{label} must be {want} from {lo:g} to {hi:g}.")
            return None
        return int(v) if integer else v

    def key(self, label, required=True):
        v = self.text("key", label, required=required)
        if v and not KEY.fullmatch(v):
            self.fail(f'{label} must look like "A minor", "F# minor" or "Bb major".')
        return v

    def flag(self, key):
        return self.body.get(key) is True


def _abs(ctx, value):
    p = Path(str(value))
    return p if p.is_absolute() else ctx.root / p


def _offered(ctx, value, listing):
    """True when the path value is one of the ids a listing offered (by resolved path)."""
    try:
        want = _abs(ctx, value).resolve()
    except (OSError, RuntimeError):
        return None
    return want if want in {_abs(ctx, x["id"]).resolve() for x in listing} else None


def _file_in(ctx, f, label, value, suffixes):
    """A file the page may name: inside the repository or the output folder, never on the card."""
    try:
        p = guards.safe_path(str(_abs(ctx, value)), [ctx.root, ctx.out])
    except ValueError as e:
        f.fail(f"{label}: {e}")
        return None
    if not p.is_file():
        f.fail(f"{label}: {p} is not a file.")
        return None
    if p.suffix.lower() not in suffixes:
        f.fail(f"{label}: use one of {', '.join(suffixes)}.")
        return None
    return p


def _newest(roots, pattern, skip=("eval",)):
    """Files under the roots that match, newest first. Folders named in skip are left out: evaluation takes
    (eval), and the stems of a song (stems), which also end in _full.wav."""
    found = []
    for base in roots:
        if not base.is_dir():
            continue
        for p in base.rglob(pattern):
            if p.is_file() and not set(p.relative_to(base).parts[:-1]) & set(skip):
                found.append(p)
    return [{"id": str(p), "name": p.name} for p in sorted(found, key=lambda x: -x.stat().st_mtime)[:300]]


def _songs(ctx):
    return _newest([ctx.out, ctx.scratch], "*_full.wav", skip=("eval", "stems", "vox"))


def _listing_ids(ctx, rows):
    """Turn absolute ids into the ids the page sends back: repository-relative when inside it."""
    for r in rows:
        r["id"] = ctx.rel(r["id"])
    return rows


def _presets(ctx):
    d = ctx.root / PRESET_DIR
    return sorted(p.relative_to(ctx.root).as_posix() for p in d.glob("*.toml")) if d.is_dir() else []


def _lyrics(ctx):
    d = ctx.root / LYRICS_DIR
    return sorted(p.name for p in d.glob("*.txt")) if d.is_dir() else []


def options(ctx):
    presets = _presets(ctx)
    return {
        "presets": presets,
        "default_preset": PRESET_DEFAULT if PRESET_DEFAULT in presets else (presets[0] if presets else ""),
        "lyrics": _lyrics(ctx),
        "songs": _listing_ids(ctx, _songs(ctx)),
        "vocal_stems": _listing_ids(ctx, _newest([ctx.out, ctx.scratch], "*_vocals_full.wav")),
        "sounds": _listing_ids(ctx, _newest([ctx.out / "kit" / "oneshots"], "*.wav")),
    }


def _sfx(ctx, f):
    prompt = f.text("prompt", "Prompt", required=True, limit=600)
    n = f.number("n", "Variations", 1, 8, default=4, integer=True)
    dur = f.number("dur", "Seconds", 3, 30, default=3.0)
    seed = f.number("seed", "Seed", -1, SEED_MAX, default=-1, integer=True)
    texture = f.flag("texture")
    if f.problems:
        return [], False
    argv = ["sfx", prompt, "-n", str(n), "--seed", str(seed), "--dur", f"{dur:g}"]
    return (argv + (["--texture"] if texture else [])), f.flag("scratch")


def _loop(ctx, f):
    prompt = f.text("prompt", "Prompt", required=True, limit=600)
    bpm = f.number("bpm", "Tempo (BPM)", *BPM)
    bars = f.number("bars", "Bars", 1, 16, default=2, integer=True)
    n = f.number("n", "Variations", 1, 8, default=4, integer=True)
    seed = f.number("seed", "Seed", -1, SEED_MAX, default=-1, integer=True)
    if f.problems:
        return [], False
    argv = ["loop", prompt, "--bpm", f"{bpm:g}", "--bars", str(bars), "-n", str(n), "--seed", str(seed)]
    return argv, f.flag("scratch")


def _kit(ctx, f):
    name = f.text("name", "Kit name", required=True, limit=24)
    if name and not KIT_NAME.fullmatch(name):
        f.fail("Kit name: letters, digits, spaces, underscores or hyphens, up to 24 characters, starting with a "
               "letter or digit.")
    raw = f.body.get("files") or []
    if not isinstance(raw, list) or len(raw) > KIT_SLOTS:
        f.fail(f"Kit: give at most {KIT_SLOTS} slots.")
        raw = []
    slots = [str(x or "").strip() for x in raw] + [""] * (KIT_SLOTS - len(raw))
    count = sum(1 for s in slots if s)
    if not all(slots[:count]):           # filled slots must be the first `count` ones
        f.fail("Kit: fill the slots from Kick down, with no gap.")
    if f.problems:
        return [], False
    if count:
        paths = []
        for i, s in enumerate(slots[:count], 1):
            p = _file_in(ctx, f, f"Slot {i}", s, SOUND_EXT)
            if p:
                paths.append(str(p))
        if f.problems:
            return [], False
        return ["kit", name, *paths], f.flag("scratch")
    style = f.text("style", "Style", limit=200, default="dub techno")
    seed = f.number("seed", "Seed", -1, SEED_MAX, default=-1, integer=True)
    if f.problems:
        return [], False
    return ["kit", name, "--style", style, "--seed", str(seed)], f.flag("scratch")


def _song(ctx, f):
    caption = f.text("caption", "Caption", required=True, limit=4000)
    bpm = f.number("bpm", "Tempo (BPM)", *BPM)
    key = f.key("Key")
    bars = f.number("bars", "Bars", 1, 256, default=128, integer=True)
    takes = f.number("takes", "Takes", 1, 2, default=1, integer=True)
    seed = f.number("seed", "Seed", -1, SEED_MAX, default=-1, integer=True)
    preset = f.text("preset", "Preset", default=PRESET_DEFAULT)
    lyrics = f.text("lyrics", "Lyrics file")
    lang = f.text("lang", "Language", default="ar")
    name = f.text("name", "Name")
    instrumental, own_caption, evaluation = f.flag("instrumental"), f.flag("own_caption"), f.flag("eval")
    if preset not in _presets(ctx):
        f.fail("Preset: pick one of the presets in specs/song.")
    if lyrics and lyrics not in _lyrics(ctx):
        f.fail("Lyrics: pick a file from lyrics/.")
    if lang and not LANG.fullmatch(lang):
        f.fail("Language: a language code such as ar or en.")
    if name and not NAME.fullmatch(name):
        f.fail("Name: letters, digits, underscores or hyphens, up to 40 characters.")
    if instrumental and lyrics:
        f.fail("Instrumental and a lyrics file cannot both be set.")
    if f.problems:
        return [], False
    argv = ["song", caption, "--bpm", f"{bpm:g}", "--key", key, "--bars", str(bars), "-n", str(takes),
            "--seed", str(seed), "--preset", str(ctx.root / preset), "--lang", lang]
    if lyrics:
        argv += ["--lyrics", str(ctx.root / LYRICS_DIR / lyrics)]
    if instrumental:
        argv.append("--instrumental")
    if own_caption:
        argv.append("--own-caption")
    if evaluation:
        argv.append("--eval")
    if name:
        argv += ["--name", name]
    return argv, f.flag("scratch")


def _stems(ctx, f):
    song = f.text("song", "Song", required=True)
    p = _offered(ctx, song, _songs(ctx)) if song else None
    if song and p is None:
        f.fail("Stems: pick a song from the list. Evaluation takes are not offered: prep the approved take first.")
    if f.problems:
        return [], False
    # the song log is read from TVAI_OUT, so the job runs where the song is
    return ["stems", str(p)], p.is_relative_to(ctx.scratch.resolve())


def _vocal_chops(ctx, f):
    stem = f.text("stem", "Stem file", required=True)
    bpm = f.number("bpm", "Project tempo (BPM)", *BPM)
    src = f.number("src_bpm", "Stem tempo (BPM)", *BPM, optional=True)
    key = f.key("Key", required=False)
    name = f.text("name", "Name")
    max_bars = f.number("max_bars", "Longest piece (bars)", 1, 16, default=4, integer=True)
    pickup = f.number("pickup_steps", "Pickup (16ths)", 1, 15, default=8, integer=True)
    p = _file_in(ctx, f, "Stem file", stem, (".wav",)) if stem else None
    if name and not NAME.fullmatch(name):
        f.fail("Name: letters, digits, underscores or hyphens, up to 40 characters.")
    if f.problems or p is None:
        return [], False
    argv = ["vocal-chops", str(p), "--bpm", f"{bpm:g}", "--max-bars", str(max_bars),
            "--pickup-steps", str(pickup)]
    if src is not None:
        argv += ["--src-bpm", f"{src:g}"]
    if key:
        argv += ["--key", key]
    if name:
        argv += ["--name", name]
    return argv, p.is_relative_to(ctx.scratch.resolve())     # as stems: the song log decides


BUILDERS = {"sfx": _sfx, "loop": _loop, "kit": _kit, "song": _song, "stems": _stems, "vocal-chops": _vocal_chops}


def build(ctx, body):
    """(command, argv, scratch) for a request, or raises ValueError with every problem."""
    cmd = str(body.get("cmd", ""))
    if cmd not in BUILDERS:
        raise ValueError(f"Unknown command {cmd!r}.")
    f = Form(body)
    argv, scratch = BUILDERS[cmd](ctx, f)
    if f.problems:
        raise ValueError("\n".join(f.problems))
    return cmd, argv, scratch


def warnings_for(kind, caption, lyrics_text="", key=""):
    """Warnings about a prompt (kind song, loop or sound); one sentence each. They never block a run."""
    out = []
    sad = sorted({m.group(1).lower() for m in SAD.finditer(caption)})
    if sad:
        out.append(f"The caption uses sad mood words ({', '.join(sad)}); the no sad music rule keeps sad moods out "
                   "of every project, so use uplifting, warm, euphoric or hypnotic words.")
    missing = [k for k in KEYWORDS if k.lower() not in caption.lower()]
    if missing:
        head = ("has none of the eight keywords" if len(missing) == len(KEYWORDS)
                else f"misses {len(missing)} of the eight keywords")
        out.append(f"The prompt {head} ({', '.join(missing)}); the generative prompt rule asks for all eight, "
                   "word for word.")
    if kind in ("song", "loop") and not REVERB_OK.search(caption):
        out.append("The prompt asks for no dry or little reverb; the reverb restraint rule asks for a dry, close mix "
                   "with a short, subtle room, because space comes later from the Tonverk sends.")
    if kind == "song":
        tokens = math.ceil(len(caption) / 4)
        if tokens > TOKEN_LIMIT:
            out.append(f"The caption is about {tokens} tokens (estimate: characters divided by four); ACE-Step cuts "
                       f"the prompt at 256 tokens with the metas after it, so keep it under about {TOKEN_LIMIT}.")
        found = [p for p, rx in BANNED_RE if rx.search(lyrics_text)]
        if found:
            out.append(f"The lyrics use stock phrases banned by the lyrics rule ({', '.join(found)}); write love "
                       "through fresh images instead.")
        if key.endswith("minor"):
            out.append(f"The key {key} is minor: check the scale with the no sad music rule before a new song.")
    return out


def register(studio, ctx):
    def get_options(s, r):
        return 200, options(ctx)

    def check(s, r):
        f = Form(r.body)
        kind = str(r.body.get("kind", "song"))
        if kind not in ("song", "loop", "sound"):
            return 422, {"problems": ["Kind must be song, loop or sound."]}
        caption = f.text("caption", "Caption", required=True, limit=4000)
        lyrics = f.text("lyrics", "Lyrics file")
        key = f.key("Key", required=False)
        lyrics_text = ""
        if lyrics:
            if lyrics not in _lyrics(ctx):
                f.fail("Lyrics: pick a file from lyrics/.")
            else:
                lyrics_text = (ctx.root / LYRICS_DIR / lyrics).read_text(errors="replace")
        if f.problems:
            return 422, {"problems": f.problems}
        return 200, {"warnings": warnings_for(kind, caption, lyrics_text, key)}

    def make(s, r):
        try:
            cmd, argv, scratch = build(ctx, r.body)
        except ValueError as e:
            return 422, {"problems": str(e).split("\n")}
        out = None
        if scratch:
            ctx.scratch.mkdir(parents=True, exist_ok=True)
            out = ctx.scratch
        try:
            job = ctx.runner.submit(cmd, argv[1:], scratch=out)     # the runner adds the command itself
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        return 200, job.info()

    studio.route("GET", "/api/make/options", get_options)
    studio.route("POST", "/api/make/check", check)
    studio.route("POST", "/api/make", make)
