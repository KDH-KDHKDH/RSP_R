# Comparison Notebooks

`comparison/notebooks/` 存放只读结果查看 notebook。

Current maintained entry:

- `comparison_dashboard.ipynb`

这个 notebook：

- 只读取两个正式结果面：
  - `siouxfalls_shared_v1 / sioux_shared_benchmark_batch`
  - `anaheim_shared_50x50_v1 / anaheim_shared_50x50_batch`
- 直接扫描项目侧 `benchmark_report.json` 与 `result.json`
- 用文件修改时间作为“最新产物时间”代理
- 明确保留不同任务族和指标语义，不做统一总分
- 提供中文查看区块：指标清单、最新正式结果、同类算法比较、综合能力画像、单算法跨数据集概览、单条结果下钻
- 会把当前 view 导出到 `comparison/outputs/view/`
- 不执行任何子项目 runner

推荐从仓库根目录启动：

```bash
uv run python -m jupyter lab comparison/notebooks/comparison_dashboard.ipynb
```

该 notebook 依赖 [`comparison/catalog.py`](../catalog.py) 提供扫描和表构造逻辑，并依赖 `notebook_bootstrap.py` 与 `view_exports.py` 处理导入路径和 view 导出。
