# Contributing

All contributors are welcome, coders or not. A report of what worked or broke on your Tonverk, with its OS version,
helps as much as a pull request.

- Run `make test` before a pull request. It needs no card. A test that needs something you do not have is skipped and
  says what it needs: a tool under `vendor/` (README, Setup) or the maintainer's own device backups in
  `backups/card/`, which hold card contents and are not published. Say in the pull request what was skipped; the
  maintainer runs the rest. Its last line gives the totals (ok, skipped, failed). GitHub runs the same `make test` on
  every push and pull request (`.github/workflows/tests.yml`); the project tests skip there.
- A new test that needs such a file starts with `needs.paths(...)` (`tests/needs.py`). Prefer synthetic data, so that
  it runs for everyone.
- Never commit audio (`*.wav`, `*.mp3`, `*.flac`), the Elektron manual or factory sample lists, your card contents,
  tokens or API keys. `.gitignore` covers the usual cases.
- Device claims need a source: the Tonverk manual page, or a decoded project and a test. Say which.
- Do not write to a card in a test. Tests use synthetic audio and the project copies named in the test.
- Write plain English. Keep device facts and guesses apart; mark guesses UNCONFIRMED.
