# AGENTS.md

This package is an OVOS `MediaProvider` plugin. It searches YouTube Music through
`tutubo` and returns `mediavocab.Release` objects to the OCP pipeline.

## Map

| Path | Content |
|---|---|
| `ovos_media_provider_youtube_music/__init__.py` | `YouTubeMusicMediaProvider`, the whole plugin |
| `ovos_media_provider_youtube_music/locale/` | `.voc` files with the words of the service name |
| `ovos_media_provider_youtube_music/version.py` | The version. The release workflow writes it |
| `pyproject.toml` | Metadata, dependencies and the `opm.media.provider` entry point |
| `test/test_provider.py` | The search with a fake `tutubo` |
| `test/test_collections.py` | Artists, albums and the service name, with the answers in `test/recorded.json` |
| `test/test_dependency_floors.py` | The dependency floors |
| `docs/` | User pages. `docs/check_examples.py` compares their tables with the source |

## Setup and tests

`.github/workflows/build_tests.yml` installs the package with the `test` extra, with
prereleases, and runs `test/`. `coverage.yml` runs the same tests with coverage.

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/pytest test/
```

`.github/workflows/lint.yml` runs `ruff check` and `actionlint`:

```bash
ruff check .
```

Check the docs after a change of the code, a `.voc` file or `pyproject.toml`:

```bash
python3 docs/check_examples.py
```

## Rules that the tests enforce

`test/test_dependency_floors.py`:

- The `tutubo`, `mediavocab` and `ytmusicapi` floors in `pyproject.toml` exclude the
  releases that do not work.
- `ovos-utils` is a declared dependency.

`test/test_collections.py` and `test/test_provider.py`:

- A radio request returns nothing.
- The name of the service is not searched.
- One result that cannot convert does not stop the others.

`license_tests.yml` and `pip_audit.yml` check the licenses and the known
vulnerabilities of the dependencies.
