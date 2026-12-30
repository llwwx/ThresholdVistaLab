**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ThresholdVistaLab/actions/workflows/ci.yml)

<img src="assets/banner.svg" alt="ThresholdVistaLab · What does one false positive cost?" width="100%">

**Evaluate binary classification thresholds with precision, recall and adjustable error costs to check a chosen operating point.**

[Interactive demo](#interactive-demo) · [Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

## One-minute demo

An alarm at the 0.6 threshold is a false positive. At 3 units per false alarm, this single error breaks a budget of 2. A missed positive would cost 10 units.

From the checkout with Python 3.11 or later

```bash
python thresholdvistalab.py examples/error-cost.json --json
```

[Input](examples/error-cost.json) → [Full report](examples/error-cost.report.json) · `REVIEW` · exit `1`.

<img src="assets/concept.svg" alt="At 0.6 one false positive costs 3, exceeding the limit of 2. At 0.8 this sample has no errors." width="100%">

> Compare the full sweep before choosing a threshold. The example illustrates one set of costs and cannot establish a deployment threshold.

<details>
<summary>Inspect the JSON example</summary>

Reported `summary`

```json
{"samples":4,"thresholds":4,"policy_failures":1,"operating_cost":3}
```

</details>

## How to interpret the cost curve

Specify `error_costs.fp` and `error_costs.fn` as integers from 0 to 10⁹ in the same units. Every curve row reports `cost = fp × false-positive cost + fn × false-negative cost`. The optional integer `max_total` (0 to 2 × 10¹⁵) applies only at `operating_threshold` and requires that field. Equality passes.

A score equal to a threshold counts as positive. The checker reports costs for the supplied thresholds without selecting a winner. Keep the operating threshold fixed for holdout evaluation. Precision and recall floors still apply independently.

## Interactive demo

Open [demo/index.html](demo/index.html) locally. The **Error cost** example loads first.

Switch the operating threshold from 0.6 to 0.8. The single false positive disappears and the example cost falls to zero.

<img src="assets/browser.png" alt="Sweep thresholds, then inspect the errors at one operating point." width="100%">

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

## Why ThresholdVistaLab?

- A tied score crosses the threshold.
- Precision drops at the operating point.
- A threshold misses the recall target.

## How it works

For binary scores, enumerate user-chosen thresholds and calculate class-sensitive metrics, including undefined precision/recall. A declared operating threshold is checked against a floor without choosing the best on test data.

## Quick start

You can also open [demo/index.html](demo/index.html), choose any of the three examples or edit the JSON, then select **Analyze**.

Run the script directly from the checkout with **Python 3.11+**. The runtime uses only the standard library.

```bash
python thresholdvistalab.py examples/clean.json
python -m pip install .
thresholdvistalab examples/clean.json --json
```

The next command intentionally exits with code 1. Inspect the report to see why the example needs review.

```bash
thresholdvistalab examples/flagged.json
```

<img src="assets/demo.svg" alt="ThresholdVistaLab terminal runs, clean.json exits 0 and flagged.json exits 1" width="100%">

## Integration

### A single change that triggers review

Modify the passing example in memory. The original file stays intact.

```python
import json
from pathlib import Path
from thresholdvistalab import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["operating_threshold"] = 0.6
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

Expected summary

```json
{
  "samples": 4,
  "thresholds": 4,
  "policy_failures": 1
}
```

### CI check

After installation, use a passing fixture for the job and save the JSON for inspection. Replace the path with your input to enforce the same check.

```bash
thresholdvistalab examples/clean.json --json > report.json
```

## Input and output

records: score [0,1] and truth boolean. thresholds: list in [0,1]; operating_threshold optional; min_precision/min_recall optional. Equal scores count as positives at >= threshold.

The table describes [clean.json](examples/clean.json) and [flagged.json](examples/flagged.json). Counts in parentheses give collection sizes. A dash marks an omitted field.

| Input field | clean | flagged |
| --- | --- | --- |
| `records` | array (4) | array (4) |
| `thresholds` | array (4) | array (4) |
| `operating_threshold` | `0.8` | `0.6` |
| `min_precision` | `0.9` | `0.9` |
| `min_recall` | `0.9` | — |

The report contains `schema_version`, a boolean `ok`, measures in `summary` and supporting evidence in `details`.

| Summary field | clean | flagged |
| --- | --- | --- |
| `samples` | `4` | `4` |
| `thresholds` | `4` | `4` |
| `policy_failures` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## CLI reference

```text
thresholdvistalab [-h] [--version] [--json] input
```

Use `--json` for structured output, `--version` for the installed version and `-h` for help.

| Exit | Meaning |
| ---: | --- |
| 0 | The input passed the configured check. |
| 1 | A valid input needs review. Inspect `details`. |
| 2 | Usage or input error. Read stderr before retrying. |

## Scope and limits

Descriptive performance curves only. Choose a threshold on validation data, not the holdout.

## Related projects

[scikit-learn](https://github.com/scikit-learn/scikit-learn). Scikit-learn offers mature threshold tools. This project provides a small offline fixed-operating-point policy report and editable browser view.

## Development

<img src="assets/badges.svg" alt="Python 3.11+, standard library, v0.1.0, 0BSD" width="490">

The [workflow](.github/workflows/ci.yml) checks Python 3.11 and 3.12 on Linux, Windows and macOS. In a fresh environment, run these commands from the repository root in Bash.

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[Tests](tests/) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

## License

[Zero-Clause BSD (0BSD)](LICENSE)
