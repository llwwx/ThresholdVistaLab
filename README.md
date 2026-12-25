<div align="center">

<img src="assets/banner.svg" alt="ThresholdVistaLab · See classifier trade-offs at explicit thresholds without test-set selection." width="100%">

**See classifier trade-offs at explicit thresholds without test-set selection.**

<img src="assets/badges.svg" alt="Python 3.11+, no dependencies, v0.1.0, Ruff 0.17.8, 0BSD" height="22">

**English** · [简体中文](README.zh-CN.md) · [Actions](https://github.com/llwwx/ThresholdVistaLab/actions/workflows/ci.yml)

[Quick start](#quick-start) · [Integration](#integration) · [Input and output](#input-and-output) · [CLI reference](#cli-reference) · [Development](#development)

</div>

## Why ThresholdVistaLab?

- A tied score crosses the threshold.
- Precision drops at the operating point.
- A threshold misses the recall target.

<img src="assets/concept.svg" alt="Compare clean and flagged examples · policy_failures" width="100%">

## Quick start

[Watch the walkthrough](assets/walkthrough.mp4) · 13.5 seconds, silent with English captions.

Open [demo/index.html](demo/index.html) locally in your browser. Select either fixture or edit the input.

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

<img src="assets/demo.svg" alt="ThresholdVistaLab terminal output for both fixtures, exit codes 0 and 1" width="100%">

## How it works

For binary scores, enumerate user-chosen thresholds and calculate class-sensitive metrics, including undefined precision/recall. A declared operating threshold is checked against a floor without choosing the best on test data.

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
