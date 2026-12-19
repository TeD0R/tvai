# Contributing

Issues and pull requests are welcome.

- Run `make test` before a pull request. It needs no models and no card. The project tests use the RocksDB
  environment in `vendor/rocksdb/.venv` (`rocksdict`); see `Makefile`.
- Never commit audio (`*.wav`, `*.mp3`, `*.flac`), the Elektron manual or factory sample lists, your card contents,
  tokens or API keys. `.gitignore` covers the usual cases.
- Device claims need a source: the Tonverk manual page, or a decoded project and a test. Say which.
- Do not write to a card in a test. Tests use synthetic audio and the project copies named in the test.
- Write plain English. Keep device facts and guesses apart; mark guesses UNCONFIRMED.
