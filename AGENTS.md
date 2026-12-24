# ovos-lang-detector-classics-plugin

Language detection plugins for OpenVoiceOS: four that wrap one library each, and a voter that combines the scores of several detectors.

## Map

| Path | Content |
|---|---|
| `ovos_lang_detector_classics_plugin/__init__.py` | `VotingLangDetectPlugin` |
| `ovos_lang_detector_classics_plugin/neon_cld2.py` | `Pycld2Detector` (`pycld2`) |
| `ovos_lang_detector_classics_plugin/cld3.py` | `Cld3Detector` (`gcld3`) |
| `ovos_lang_detector_classics_plugin/neon_langdetect.py` | `LangDetectDetector` (`langdetect`) |
| `ovos_lang_detector_classics_plugin/neon_fastlang.py` | `FastLangDetector` (`fastlang`) |
| `ovos_lang_detector_classics_plugin/version.py` | version, written by the release workflow |
| `pyproject.toml` | metadata, extras, `opm.lang.detect` entry points |
| `tests/` | cld2 config and voter tests |
| `docs/` | user documentation and `check_examples.py` |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e ".[test]"
.venv/bin/python -m pytest tests
```

`.github/workflows/build-tests.yml` installs the `test` extra and runs `tests`. That extra installs no detection library. `tests/test_cld2.py` uses a stand-in for `pycld2` when it is absent.

## Lint and checks

```bash
ruff check .
python3 docs/check_examples.py
```

- `.github/workflows/lint.yml` runs ruff.
- `.github/workflows/opm-check.yml` checks that ovos-plugin-manager finds the plugins.
- `.github/workflows/license_check.yml` and `pip_audit.yml` check the dependencies.
- No workflow runs `docs/check_examples.py`. Run it after you change an entry point, a config key, a default or a test value that the pages quote.

## Rules that the tests enforce

- A voter detector that raises an error does not stop the vote. When all of them raise, `detect_probs` returns `{}`.
- `Pycld2Detector` works with no config. For unknown text, `detect` returns the `lang` of the config, or `en-US`.
- `Pycld2Detector` sends a hint to CLD2 only when `boost` is set.

## Add a detector

1. Subclass `ovos_plugin_manager.templates.language.LanguageDetector`.
2. Implement `detect` and `detect_probs`.
3. Register the class in the `opm.lang.detect` group of `pyproject.toml`.
4. Start the entry point name with `ovos-lang-detector-plugin-`. Put the plugin in the tables of `README.md` and `docs/algorithms.md`, and put each config key that it reads in the config table of `README.md`.
5. Run `python3 docs/check_examples.py`. The script reads the plugin list from `pyproject.toml`.

## Release

A merged pull request to `dev` publishes an alpha (`release_workflow.yml`). A pull request that changes only documentation publishes none. Documentation is a Markdown page in the root or in `docs/`, or an image in `docs/`. A change to `CHANGELOG.md` or to `docs/check_examples.py` publishes an alpha. Do not edit `version.py` by hand.
