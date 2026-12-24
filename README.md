# Lang Classifier Classics
<!-- agent-hint
covers: what the plugins do, how to install them, their config keys and one example
source: pyproject.toml, ovos_lang_detector_classics_plugin/__init__.py, ovos_lang_detector_classics_plugin/neon_cld2.py, tests/test_cld2.py
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This package holds five language detection plugins for [OpenVoiceOS](https://github.com/OpenVoiceOS). A language detection plugin reads a text and gives the language code of that text. Four plugins each use one detection library. The fifth plugin, the voter, runs other detection plugins and combines their scores.

| Entry point | Class | Library |
|---|---|---|
| `ovos-lang-detector-plugin-voter` | `VotingLangDetectPlugin` | the plugins that you give it |
| `ovos-lang-detector-plugin-cld2` | `Pycld2Detector` | [pycld2](https://github.com/aboSamoor/pycld2) |
| `ovos-lang-detector-plugin-cld3` | `Cld3Detector` | [gcld3](https://github.com/google/cld3) |
| `ovos-lang-detector-plugin-langdetect` | `LangDetectDetector` | [langdetect](https://github.com/Mimino666/langdetect) |
| `ovos-lang-detector-plugin-fastlang` | `FastLangDetector` | [fastlang](https://github.com/kootenpv/fastlang) |

## Install

PyPI holds only alpha releases of this package, thus the command has `--prerelease=allow`.

```bash
uv pip install --prerelease=allow ovos-lang-detector-classics-plugin pycld2 langdetect fastlang
```

Run the command in the environment of the program that loads the plugin. Then restart that program.

The package alone installs no detection library. With its default weights, the voter needs `pycld2`, `langdetect` and `fastlang`. It raises `RuntimeError` when one of them is absent.

The `all` extra installs the four detection libraries. It includes `gcld3`, the library of the cld3 plugin:

```bash
uv pip install --prerelease=allow "ovos-lang-detector-classics-plugin[all]"
```

`gcld3` has no wheel for the Python versions that this package supports, thus the installer builds it from source. When that build fails, the full command fails.

## Configuration

Add this to `mycroft.conf`:

```json
{
  "language": {
    "detection_module": "ovos-lang-detector-plugin-voter",
    "ovos-lang-detector-plugin-voter": {
      "weights": {
        "ovos-lang-detector-plugin-cld2": 0.8,
        "ovos-lang-detector-plugin-langdetect": 1.0,
        "ovos-lang-detector-plugin-fastlang": 1.0
      }
    }
  }
}
```

The `weights` in this block are the default values. To use one detector without the voter, put its entry point name in `detection_module`.

| Plugin | Key | Default | Effect |
|---|---|---|---|
| `ovos-lang-detector-plugin-voter` | `weights` | the values in the block above | Gives a weight to each detector entry point name. Your map replaces the default map. An empty map raises `ValueError`. |
| `ovos-lang-detector-plugin-voter` | `use_max` | not set | When true, a language gets its highest weighted score, not the mean. |
| `ovos-lang-detector-plugin-cld2` | `lang` | `en-US` | `detect` returns this value when CLD2 names no language. |
| `ovos-lang-detector-plugin-cld2` | `boost` | not set | When true, the plugin sends a language hint to CLD2. |
| `ovos-lang-detector-plugin-cld2` | `hint_lang` | the value of `lang` | The hint that the plugin sends when `boost` is true. |

The cld3, langdetect and fastlang plugins read no config key.

- The `OVOSLangDetectionFactory` of ovos-plugin-manager reads `language.detection_module` and the block of that plugin. When the block of the plugin has no `lang`, the factory adds the `lang` of `language`, or else the global `lang`.
- `ovos-translate-server` gets the plugin name from its `--detect-engine` flag. Release 0.0.2 reads the plugin settings from `language.<plugin name>`. The prereleases from 0.9.1a1 read them from `language_detection.<plugin name>`, or else from a top-level `<plugin name>` block.
- The voter creates each detector with no config. Thus the `cld2` keys have no effect inside a vote.
- When you set `boost`, set `hint_lang` to a CLD2 code such as `pt`. `pycld2` raises `pycld2.error` for a hint that CLD2 does not know, for example `kab`.

## Example

This example needs `pycld2`. [tests/test_cld2.py](tests/test_cld2.py) holds the values in the comments.

```python
from ovos_lang_detector_classics_plugin.neon_cld2 import Pycld2Detector

detector = Pycld2Detector()
print(detector.detect("era uma vez um assistente de voz"))        # pt
print(detector.detect_probs("era uma vez um assistente de voz"))  # {'pt': 0.97}
print(detector.detect("ok"))                                      # en-US
```

## Limits

The voter can name the wrong language for a short sentence: [issue #30](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin/issues/30). [Voting](docs/voting.md) gives the cause.

## Documentation

| Page | What you get there |
|---|---|
| [Detectors](docs/algorithms.md) | What each of the four library plugins returns |
| [Voting](docs/voting.md) | How the voter combines the scores, and its limits |
| [Use from Python](docs/python.md) | How to create a detector in your code, and the errors to catch |
| [Translation plugins](https://openvoiceos.github.io/beta-technical-manual/translation-plugins/) (OpenVoiceOS technical manual) | The translation and language detection plugins of OpenVoiceOS |

## Related projects

- [ovos-plugin-manager](https://github.com/OpenVoiceOS/ovos-plugin-manager) defines the `LanguageDetector` base class of these plugins.
- [ovos-translate-server](https://github.com/OpenVoiceOS/ovos-translate-server) gives language detection and translation plugins an HTTP interface.

## Credits

The cld2, fastlang and langdetect plugins come from [NeonGeckoCom](https://github.com/NeonGeckoCom): [neon-lang-plugin-cld2](https://github.com/NeonGeckoCom/neon-lang-plugin-cld2), [neon-lang-plugin-fastlang](https://github.com/NeonGeckoCom/neon-lang-plugin-fastlang) and [neon-lang-plugin-langdetect](https://github.com/NeonGeckoCom/neon-lang-plugin-langdetect).

## License

Apache-2.0, as [pyproject.toml](pyproject.toml) declares.
