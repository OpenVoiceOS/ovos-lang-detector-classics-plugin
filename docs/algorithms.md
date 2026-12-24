# Detectors
<!-- agent-hint
covers: the four library plugins, what detect and detect_probs return, and the limits of each
source: ovos_lang_detector_classics_plugin/neon_cld2.py, ovos_lang_detector_classics_plugin/cld3.py, ovos_lang_detector_classics_plugin/neon_langdetect.py, ovos_lang_detector_classics_plugin/neon_fastlang.py
generated: no
verify: python3 docs/check_examples.py
see: docs/voting.md
-->

This page tells you what each library plugin returns, so that you can select one or give it a weight in the voter.

All four plugins subclass `LanguageDetector` from ovos-plugin-manager. Each one has `detect(text)`, which returns one language code when the library finds a language. The section of each plugin says what occurs when the library finds none. Each one has `detect_probs(text)`, which returns a map of language codes to scores.

The plugins give the codes of their library. They do not convert the codes to one common form. The `available_languages` property of each plugin is an empty set, thus read the language list of the library.

The code of this package makes no network request.

| Entry point | Class | Module |
|---|---|---|
| `ovos-lang-detector-plugin-cld2` | `Pycld2Detector` | `ovos_lang_detector_classics_plugin.neon_cld2` |
| `ovos-lang-detector-plugin-cld3` | `Cld3Detector` | `ovos_lang_detector_classics_plugin.cld3` |
| `ovos-lang-detector-plugin-langdetect` | `LangDetectDetector` | `ovos_lang_detector_classics_plugin.neon_langdetect` |
| `ovos-lang-detector-plugin-fastlang` | `FastLangDetector` | `ovos_lang_detector_classics_plugin.neon_fastlang` |

## cld2

[pycld2](https://pypi.org/project/pycld2/) gives Python bindings for CLD2, the Compact Language Detector 2. The pycld2 page says that it supports over 165 languages. `pycld2.DETECTED_LANGUAGES` holds the languages that it can detect. `pycld2.LANGUAGES` holds the names and codes that it accepts as a hint.

- `detect` returns the code of the first language that CLD2 gives. When CLD2 names no language, it returns the `lang` of the config, or `en-US`.
- `detect_probs` returns each language that CLD2 names. The score is the percent value that CLD2 gives for that language, divided by 100. When CLD2 names no language, the map is empty.
- The plugin keeps results that CLD2 marks as not reliable.
- `detect` and `detect_probs` can raise `pycld2.error`. [Errors](python.md#errors) gives the causes.

The [README](../README.md#configuration) lists the `lang`, `boost` and `hint_lang` keys.

## cld3

[gcld3](https://pypi.org/project/gcld3/) holds CLD3, a neural network model for language identification, and its trained model.

- The plugin creates the identifier with `min_num_bytes=0` and `max_num_bytes=1000`.
- `detect` returns one code. It returns `None` when CLD3 gives `und` (unknown).
- `detect_probs` asks for three languages at most and removes `und`.

The default weights of the voter do not include this plugin. To add it, install `gcld3` and put `ovos-lang-detector-plugin-cld3` in `weights`.

## langdetect

[langdetect](https://pypi.org/project/langdetect/) is a Python port of the language-detection library of Nakatani Shuyo.

- `detect` returns the result of `langdetect.detect`.
- `detect_probs` returns the languages and probabilities of `langdetect.detect_langs`.
- When no language has a probability above 0.1, `detect` returns `unknown` and the map of `detect_probs` is empty.
- When the library finds no feature in a text, `detect` and `detect_probs` raise `LangDetectException`. A text with only digits is one example.
- The library is not deterministic. A short or ambiguous text can get a different result on each call. To get the same result each time, set `langdetect.DetectorFactory.seed = 0` before the first detection. The plugin does not set a seed: [issue #30](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin/issues/30).

The langdetect page lists 55 languages. The list holds `pt`, `es`, `fr`, `it`, `de`, `nl`, `da`, `hi` and `bn`. It holds no `kab` and no `mwr`. It has one `pt` code for pt-PT and pt-BR, and one `es` code for es-CO. It gives Chinese as `zh-cn` and `zh-tw`.

## fastlang

The PyPI summary of [fastlang](https://pypi.org/project/fastlang/) is "Fast Detection of Language without Dependencies".

- `detect` returns the `lang` value of `fastlang(text)`. It returns `None` when the library finds no word of its word lists in the text.
- `detect_probs` returns the `probabilities` value of `fastlang(text)`. The map holds all the languages of the library, and a language with no match has the score 0. When no word matches, the map is empty.

The library reads only the first 1000 characters of a text. It knows 14 languages, and `fastlang.known_languages` holds the list. The list holds `pt`, `es`, `fr`, `it`, `de`, `nl` and `da`. It holds no `kab`, no `hi`, no `bn` and no `mwr`. It has one `pt` code for pt-PT and pt-BR, and one `es` code for es-CO.

---

[Home](index.md) · [Next →](voting.md)
