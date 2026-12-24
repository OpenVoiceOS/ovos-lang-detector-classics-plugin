# Voting
<!-- agent-hint
covers: how VotingLangDetectPlugin loads detectors, combines their scores, and where it fails
source: ovos_lang_detector_classics_plugin/__init__.py, tests/test_voting_exception_handling.py
generated: no
verify: python3 docs/check_examples.py
see: docs/python.md
-->

This page tells you how the voter combines the scores of its detectors, so that you can set the weights and know the limits.

## Load

The voter reads `weights` when you create it. Each key is the entry point name of a language detection plugin. The name can belong to this package or to a different one. The voter loads each plugin and creates it with no config.

When a plugin does not load or does not start, the voter raises `RuntimeError`.

The default weights are:

| Detector | Weight |
|---|---|
| `ovos-lang-detector-plugin-cld2` | 0.8 |
| `ovos-lang-detector-plugin-langdetect` | 1.0 |
| `ovos-lang-detector-plugin-fastlang` | 1.0 |

## Vote

```mermaid
flowchart LR
    T[text] --> D[detect_probs of each detector]
    D --> W[score x weight]
    W --> C[one list for each language code]
    C --> M{use_max}
    M -->|true| X[highest value]
    M -->|false or not set| A[mean value]
```

1. The voter calls `detect_probs` on each detector.
2. It multiplies each score by the weight of the detector.
3. It groups the results by the exact code string. Thus `zh-cn` and `zh` are two languages.
4. It computes the mean of each group. With `use_max`, it takes the highest value.
5. `detect` returns the code with the highest result.

The mean uses each detector that has the language in its map, also with a score of 0. For example, two detectors have weight 1.0. The first gives `{"en": 0.6, "de": 0.4}` and the second gives `{"en": 0.8, "de": 0.2}`. The voter gives `en` 0.7 and `de` 0.3.

When the fastlang plugin finds a language, its map holds all of its 14 languages. The languages with no match have the score 0. These zeros lower the mean of those languages.

The voter does not normalize the results, thus their sum can be different from 1. A weight below 1.0 lowers the results of its detector.

## Failures

- A detector that raises an error in `detect_probs` gives no score for that text. The voter writes a debug log line and continues with the other detectors.
- When no detector names a language, `detect_probs` returns an empty map and `detect` raises `ValueError`.

## Limits

- A detector that does not have a language in its map does not lower the score of that language. One detector with a high score can beat two detectors that agree on a different language: [issue #30](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin/issues/30).
- The `langdetect` plugin sets no seed. The voter can thus give different results for the same text: [issue #30](https://github.com/OpenVoiceOS/ovos-lang-detector-classics-plugin/issues/30).

---

[← Prev](algorithms.md) · [Home](index.md) · [Next →](python.md)
