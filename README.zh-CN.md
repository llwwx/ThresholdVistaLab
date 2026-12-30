[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/ThresholdVistaLab/actions/workflows/ci.yml)

<img src="assets/banner.zh-CN.svg" alt="ThresholdVistaLab · 一次误报的代价有多大？" width="100%">

**对照精确率、召回率和误报漏报代价，检查二分类模型选定的阈值是否满足要求。**

[交互演示](#交互演示) · [快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

## 一分钟试跑

阈值 0.6 处恰有一条误报。每条误报代价为 3，已经超过总预算 2。若出现漏报，每条代价为 10。

在仓库根目录用 Python 3.11 或更高版本运行

```bash
python thresholdvistalab.py examples/error-cost.json --json
```

[输入](examples/error-cost.json) → [完整报告](examples/error-cost.report.json)，`REVIEW`，退出码 `1`。

<img src="assets/concept.zh-CN.svg" alt="阈值为 0.6 时出现一次误报，代价为 3，超过上限 2。这个样本在 0.8 时没有分类错误。" width="100%">

> 选阈值前先查看完整扫描结果。本例只展示给定代价下的表现，不能据此决定部署阈值。

<details>
<summary>查看 JSON 示例</summary>

报告中的 `summary`

```json
{"samples":4,"thresholds":4,"policy_failures":1,"operating_cost":3}
```

</details>

## 怎样解读代价曲线

设置 `error_costs.fp` 和 `error_costs.fn`，二者均为 0 到 10⁹ 的整数且单位一致。每个曲线点都报告 `cost = 误报数 × 误报单价 + 漏报数 × 漏报单价`。可选的整数 `max_total`（0 到 2 × 10¹⁵）只约束 `operating_threshold`，使用时必须提供该工作点。恰好等于上限时通过。

分数等于阈值时计为正例。工具列出给定阈值的代价，不自动选择最佳阈值。保留集评估应固定工作点，精确率和召回率下限仍独立生效。

## 交互演示

在本地打开 [demo/index.html](demo/index.html)，点击右上角的 **简体中文**。页面默认载入 **错误代价** 样例。

把工作阈值从 0.6 改为 0.8。唯一一次误报消失，样例代价降至零。

<img src="assets/browser.png" alt="扫描一组阈值，查看选定工作点的分类错误。" width="100%">

[观看中文演示](assets/walkthrough.zh-CN.mp4) · 13.5 秒，无声，中文字幕。

## 为什么用 ThresholdVistaLab

- 同分样本一起跨过阈值。
- 工作点的精确率下降。
- 阈值未满足召回率目标。

## 工作原理

在给定阈值上逐点计算二分类指标。分母为零的精确率或召回率标记为 `null`。固定工作点只与指定下限比较，不用测试集挑选阈值。

## 快速开始

也可以打开 [demo/index.html](demo/index.html)，切换到中文后任选三组样例之一，或编辑 JSON 并点击 **重新分析**。

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python thresholdvistalab.py examples/clean.json
python -m pip install .
thresholdvistalab examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
thresholdvistalab examples/flagged.json
```

<img src="assets/demo.zh-CN.svg" alt="ThresholdVistaLab 终端实录，clean.json 退出码 0，flagged.json 退出码 1" width="100%">

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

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

预期摘要

```json
{
  "samples": 4,
  "thresholds": 4,
  "policy_failures": 1
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
thresholdvistalab examples/clean.json --json > report.json
```

## 输入与输出

`records` 中的 `score` 和 `thresholds` 中的阈值均在 [0, 1] 内，`truth` 为布尔值。分数等于阈值时计为正例。设置 `min_precision` 或 `min_recall` 时必须提供 `operating_threshold`，只在该工作点核对下限。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `records` | 数组 (4) | 数组 (4) |
| `thresholds` | 数组 (4) | 数组 (4) |
| `operating_threshold` | `0.8` | `0.6` |
| `min_precision` | `0.9` | `0.9` |
| `min_recall` | `0.9` | — |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `samples` | `4` | `4` |
| `thresholds` | `4` | `4` |
| `policy_failures` | `0` | `1` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
thresholdvistalab [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

阈值应在验证集选定，保留集仅用于评估。

## 相关项目

[scikit-learn](https://github.com/scikit-learn/scikit-learn) 提供分类阈值分析工具。ThresholdVistaLab 支持离线核对事先指定的工作点，并提供可编辑的本地浏览器示例。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，仅用标准库，版本 0.1.0，0BSD" width="490">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
