# AA reference selection: dub and industrial roll tracks (draft)

**Main session check (2026-12-11):** all 7 qualifying tracks have a JSON in `docs/data/ref-arrangements/` (checked
by name), and a read-only query of dee-jay's `_Serato_/Library/master.sqlite` (comments holding roll and dub,
industrial, raw or warehouse, `round(rating * 5) = 5`) gives 5 tracks, as this report says. The empty list file
was removed. Widening to 3 stars is the user's call (rule from HANDOVER item 49: 5-star dub or industrial roll).


Date: 2026-12-11. Read only from dee-jay (`~/Music/dee-jay`). No audio analysed. Output list: `docs/data/ref-selection-dub-industrial.txt`.

## Result (summary)

- Rating used: Serato star rating from the Mac library (`asset.rating`, location 1), converted with `round(rating * 5)`.
- Qualifying tracks (dub or industrial, function roll, 5 stars, then 4 stars where needed): dub 7 (5 at 5 stars, 2 at 4 stars); industrial 2 (1 at 5 stars, 1 at 4 stars). Both are under 8, so the 4-star step was applied and the 8 floor is still not met. The rule names no 3-star step, so none was added.
- Every qualifying track is already analysed in `docs/data/ref-arrangements/`. All 23 dub or industrial roll tracks are analysed, including the 3-star ones. The list of NEW tracks is therefore EMPTY.

## Sources

| Source (under `~/Music/dee-jay`) | Field or place | What it gives |
|---|---|---|
| `data/tagger/predictions.jsonl` (266 rows) | `path` (relative to `/mnt/Storage/Music/Music/`), `family`, `function`, `source` (`owner` 97, `model` 169), `model_function`, `E` | Function. Own tag wins where `source == owner` |
| `_Serato_/Library/master.sqlite`, table `asset`, `location_id = 1` (Mac, 271 rows) | `rating` (REAL, 0 to 1, 0.2 = 1 star), `comments` (`style / style / function`), `genre`, `artist`, `name`, `portable_id` | Star rating, own style and function tags |
| `docs/reports/crates-dryrun.md:22` | Rating scale note | `asset.rating` is REAL 0 to 1, 0.2 = one star |
| `docs/FINDINGS.md:24` and `:77` | Comment format; rating scale | Comment is `style / style / function`; `Rating 5` = `rating >= 100` on the 0 to 100 rule scale |
| `docs/DECISIONS.md` D18 | Rating crates | 5 stars = rating >= 100 (0 to 100 scale) |
| `config/vocabulary.yaml` | `function` (`#roll`), `migrate` (`raw`, `warehouse` to `industrial`), `style_order.sound` (`dub`, `industrial`) | Style words and mapping |
| `docs/SIBLING-SOURCES.md` section 3 | What tonverk-ai reads from dee-jay | Confirms the files above |

Notes:
- `_Serato_/database V2` has no rating field (its track records carry comments but no rating). Ratings come only from `master.sqlite`.
- Location 2 is Spotify streaming (11,007 rows, no ratings). Location 3 is the old flash copy (286 rows). Neither is used for ratings.

## Path mapping

- Key: file name (basename) of each `predictions.jsonl` path against the `asset.portable_id` basename in location 1. Result: 266 of 266 matched, 0 missing, 0 ambiguous.
- Mac `portable_id` paths (`Users/USER/Music/Music/Media.localized/Music/...`) do not share the prefix of `predictions.jsonl` paths, so an exact path match fails (0 of 266). The basename match is used for labels and ratings only.
- Audio paths: `/mnt/Storage/Music/Music/` + `predictions.jsonl` `path`. All 23 style roll paths exist (23 of 23).
- Analysed set: `docs/data/ref-arrangements/*.json`, field `file`. All 23 style roll paths are in it (23 of 23). Two names differ from the ref file names but point to the same file: `Marçal - Blessing.flac` (ref file name "Maral - Blessing.json") and `Phil Berg - Dārin.flac` (ref file name "Phil Berg - Drin.json"). The `file` field confirms both.

## Selection rule as applied

1. Style: comment token `dub`, or `raw` / `warehouse` / `industrial` (mapped to industrial). Found in `asset.comments` on 41 tracks (dub 28, dub and industrial 10, industrial 3).
2. Function: `predictions.jsonl` `function`, which is the own tag where `source == owner`. Roll: 23 tracks, all `owner`, none predicted.
3. Rating: 5 stars (`rating == 1.0`) first; 4 stars (`rating == 0.8`) added because fewer than 8 per style. No 3-star step.
4. Cap of 20 per style: not reached.
5. Analysed set removed from the new list: all 7 qualifying tracks are removed, leaving none.

## Table: dub and industrial roll tracks (23, all already analysed)

Stars = `round(rating * 5)`. "Selected" = passes the rule (dub or industrial, 5 or 4 stars). "New" = not in `ref-arrangements`: no row is new.

| Artist | Title | Style | Function | Stars | Selected | Audio path |
|---|---|---|---|---|---|---|
| Marçal | Blessing | dub, industrial | roll (own) | 5 | yes | `/mnt/Storage/Music/Music/Techno/Marçal - Blessing.flac` |
| Space Drum Meditation | Banyan | dub | roll (own) | 5 | yes | `/mnt/Storage/Music/Music/Techno/Space Drum Meditation - Banyan.flac` |
| Space Drum Meditation | Nacre | dub | roll (own) | 5 | yes | `/mnt/Storage/Music/Music/Techno/Space Drum Meditation - Nacre.flac` |
| Space Drum Meditation | Sky Dancer | dub | roll (own) | 5 | yes | `/mnt/Storage/Music/Music/Techno/Space Drum Meditation - Sky Dancer.mp3` |
| Space Drum Meditation | Swamp Spirit | dub | roll (own) | 5 | yes | `/mnt/Storage/Music/Music/Techno/Space Drum Meditation - Swamp Spirit.flac` |
| Sera J | Anthrax | dub, industrial | roll (own) | 4 | yes | `/mnt/Storage/Music/Music/Techno/Sera J - Anthrax.flac` |
| Sciahri | Two Letters | dub | roll (own) | 4 | yes | `/mnt/Storage/Music/Music/Techno/Sciahri - Two Letters.flac` |
| ANNE | Gentle Loop | dub, industrial | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/ANNE - Gentle Loop.flac` |
| A.Morgan | The Answer | dub, industrial | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/A.Morgan - The Answer.flac` |
| ANNE | Heart Rate | industrial | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/ANNE - Heart Rate.flac` |
| Planetary Assault Systems | Labyrinth | dub, industrial | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/Planetary Assault Systems - Labyrinth.flac` |
| A.Paul & Dkult | Ambivalente (Original Mix) | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/A.Paul & Dkult - Ambivalente (Original Mix).mp3` |
| Phil Berg | Dārin | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/Phil Berg - Dārin.flac` |
| SERA J | In the Ceiling of the Mind | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/SERA J - In the Ceiling of the Mind.mp3` |
| Sepehr | Delicate Senses | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/Sepehr - Delicate Senses.flac` |
| Sepehr | Queen of Demons | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/Sepehr - Queen of Demons.aiff` |
| Space Drum Meditation | Dance of Tandava | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/Space Drum Meditation - Dance of Tandava.flac` |
| Space Drum Meditation | Jehol | dub | roll (own) | 3 | no | `/mnt/Storage/Music/Music/Techno/Space Drum Meditation - Jehol.mp3` |
| SERA J | Your Echo | dub | roll (own) | 2 | no | `/mnt/Storage/Music/Music/Techno/SERA J - Your Echo.mp3` |
| Sera J | Unmanned | dub | roll (own) | 2 | no | `/mnt/Storage/Music/Music/Techno/Sera J - Unmanned.flac` |
| Sepehr | Fool's Ovation | dub | roll (own) | 2 | no | `/mnt/Storage/Music/Music/Techno/Sepehr - Fool's Ovation.flac` |
| Sepehr | Genesis Domain | dub | roll (own) | 2 | no | `/mnt/Storage/Music/Music/Techno/Sepehr - Genesis Domain.mp3` |
| Sepehr | Planet Lonely (Original Mix) | dub | roll (own) | 2 | no | `/mnt/Storage/Music/Music/Techno/Sepehr - Planet Lonely (Original Mix).mp3` |

Counts of qualifying tracks (before the analysed-set removal):
- dub, 5 stars: 5 (Blessing, Banyan, Nacre, Sky Dancer, Swamp Spirit). Dub, 4 stars: 2 (Anthrax, Two Letters). Dub total 7, under 8.
- industrial, 5 stars: 1 (Blessing). Industrial, 4 stars: 1 (Anthrax). Industrial total 2, under 8.
- Qualifying and not analysed: 0.

Star counts across the 23 roll style tracks: 5 stars 5, 4 stars 2, 3 stars 11, 2 stars 5, 1 star 0, 0 stars 0, unrated 0 (total 23). Blessing and Anthrax carry both styles, so they count once here.

## Done check

Run on `docs/data/ref-selection-dub-industrial.txt`. The list is empty, so the loop tests zero lines.
