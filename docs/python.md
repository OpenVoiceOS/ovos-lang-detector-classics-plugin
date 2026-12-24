# Use from Python
<!-- agent-hint
covers: how to create the voter in code or from mycroft.conf, and the errors to catch
source: ovos_lang_detector_classics_plugin/__init__.py, ovos_lang_detector_classics_plugin/cld3.py, ovos_lang_detector_classics_plugin/neon_cld2.py, ovos_lang_detector_classics_plugin/neon_langdetect.py, ovos_lang_detector_classics_plugin/neon_fastlang.py, tests/test_cld2.py
generated: no
verify: python3 docs/check_examples.py
see: docs/voting.md
-->

This page shows how to create a detector in your code. The [Detectors](algorithms.md) page lists the module and class of each library plugin.

## The voter

This voter has one detector and needs `pycld2`. [tests/test_cld2.py](../tests/test_cld2.py) holds the value in the comment.

```python
from ovos_lang_detector_classics_plugin import VotingLangDetectPlugin

voter = VotingLangDetectPlugin({"weights": {"ovos-lang-detector-plugin-cld2": 0.8}})
probs = voter.detect_probs("era uma vez um assistente de voz")
print(round(probs["pt"], 3))  # 0.776
```

## The plugin from mycroft.conf

This code creates the plugin that `language.detection_module` names:

```python
from ovos_plugin_manager.language import OVOSLangDetectionFactory

detector = OVOSLangDetectionFactory.create()
```

## Errors

| Call | Error | Cause |
|---|---|---|
| `VotingLangDetectPlugin(config)` | `ValueError` | `weights` is empty |
| `VotingLangDetectPlugin(config)` | `RuntimeError` | a plugin in `weights` does not load or does not start |
| `detect(text)` of the voter | `ValueError` | no detector names a language |
| `detect(text)` or `detect_probs(text)` of the langdetect plugin | `LangDetectException` | the library finds no feature in the text, for example in a text with only digits |
| `detect(text)` or `detect_probs(text)` of the cld2 plugin | `pycld2.error` | `boost` is true and CLD2 does not know the hint, for example `kab` |
| `detect(text)` or `detect_probs(text)` of the cld2 plugin | `pycld2.error` | the text holds a character that CLD2 rejects, for example the control character U+0001 |

The `detect` method of the cld3 and fastlang plugins returns `None` when the library finds no language. The `detect` method of the langdetect plugin can return `unknown`. Check the result before you use it as a language code.

---

[← Prev](voting.md) · [Home](index.md)
