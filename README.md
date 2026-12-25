# ThresholdVistaLab

**See classifier trade-offs at explicit thresholds without test-set selection.**

![Actual fixture results](assets/demo.svg)

[中文说明](README.zh-CN.md) · [Input examples](examples/) · [Tests](tests/) · [License](LICENSE)

## Interactive local demo

Open [demo/index.html](demo/index.html) directly in a browser. Edit the JSON and run the actual offline computation. The browser limits may be stricter than the Python API. To re-run the optional browser checks: `python -m pip install playwright`, `python -m playwright install chromium`, then `python tools/check_browser.py`.

![Browser demo](assets/browser.png)

## Why

For binary scores, enumerate user-chosen thresholds and calculate class-sensitive metrics, including undefined precision/recall. A declared operating threshold is checked against a floor without choosing the best on test data.

## Quick start

Python 3.11+, no runtime dependencies, GPU, API keys, or network calls.

```bash
python -m pip install .
thresholdvistalab examples/clean.json
thresholdvistalab examples/flagged.json --json
```

Or run without installing: `python thresholdvistalab.py examples/clean.json`.

## Input contract

records: score [0,1] and truth boolean. thresholds: list in [0,1]; operating_threshold optional; min_precision/min_recall optional. Equal scores count as positives at >= threshold. See [clean](examples/clean.json) and [flagged](examples/flagged.json).
The analysis API returns a JSON-serializable report with `schema_version`, `ok`, `summary`, and `details`.

```python
import json
from pathlib import Path
from thresholdvistalab import analyze

path = Path("examples/clean.json")
result = analyze(json.loads(path.read_text(encoding="utf-8")), path.parent)
print(result["summary"])
```

## Real outputs (synthetic inputs)

### Clean fixture

```text
samples: 4
thresholds: 4
policy_failures: 0
exit: 0
```
### Flagged fixture

```text
samples: 4
thresholds: 4
policy_failures: 1
exit: 1
```


Exit codes: **0** means policy passed, **1** means valid input flagged a policy failure, **2** means invalid input.
Use `--json` for automation; reports are also committed in `examples/`.

## Related projects

[scikit-learn](https://github.com/scikit-learn/scikit-learn). Scikit-learn offers mature threshold tools. This project provides a small offline fixed-operating-point policy report and editable browser view.

## Limits

Descriptive performance curves only. Choose a threshold on validation data, not the holdout.

## Development

```bash
python -m unittest discover -s tests -v
python -m pip install build
python -m build
```

The workflow tests Linux, Windows, and macOS after installing a built wheel. See [CONTRIBUTING](CONTRIBUTING.md).
No remote services or physical devices are required. Licensed 0BSD.
