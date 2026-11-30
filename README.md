# env-key-diff

A tiny standard-library CLI that compares two dotenv (`.env`) files **by key**.
Values are not printed unless you explicitly ask for it, which makes it safe to
paste the output into a ticket or chat.

## Install

```sh
pip install -e .
```

Python 3.9+, no runtime dependencies.

## Usage

```sh
env-key-diff .env.example .env.local
# added: DATABASE_URL
# removed: LEGACY_TOKEN
# changed: DEBUG

env-key-diff .env.example .env.local --json
env-key-diff .env.example .env.local --json --show-values
```

`--show-values` only affects JSON output and prints before/after values for keys
that changed. Malformed lines (anything other than `KEY=VALUE`, comments or blank
lines) raise a `ValueError` naming the file and line.

## Tests

```sh
python -m unittest discover -v
```

## License

MIT — see [LICENSE](LICENSE).
