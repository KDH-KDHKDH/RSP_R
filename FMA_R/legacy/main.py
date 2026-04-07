"""RFMA 运行入口：以 paper code（FMA 文件夹）为基准输出对比。

本脚本的目标：
- 在同一网络/OD/预算 T 下，同时运行：
  1) 源码（FMA 文件夹）的 FMA 求解器
  2) 本仓库 RFMA 的 paper-like 求解器
- 输出三类对比指标：
  - prob_true：在高斯模型下的真实准点概率（解析 CDF）
  - g_delay_bound：延误概率上界（SOTA bound）
  - on_time_lower：准点概率下界 = 1 - g_delay_bound

注意：
- 本脚本仅用于“对齐验证”；更完整的参数扫掠（kappa、tf、OD 集合）可在此基础上扩展。
"""

import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

from calculator import Calculator
import GPI

map_names = {
    "Simple": 0,
    "SiouxFalls": 1,
    "Anaheim": 2,
    "Winnipeg": 3,
    "Chicago_Sketch": 4,
}


def get_csv_path(map_name: str) -> str:
    """根据地图名称获取对应的 CSV 文件路径。"""
    return f"Networks/{map_name}/{map_name}_network.csv"


_REPORT_FP = None


def log(line: str = ""):
    """统一输出：同时写控制台与报告文件（若已打开）。"""
    print(line)
    if _REPORT_FP is not None:
        _REPORT_FP.write(str(line) + "\n")
        _REPORT_FP.flush()


def _get_report_path(
    base_dir: Path,
    map_name: str,
    origin_node: int,
    destination_node: int,
    kappa: float,
    tf: float,
    K: int,
):
    """根据参数生成报告文件路径。"""
    out_dir = base_dir / "outputs"
    os.makedirs(out_dir, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_map = str(map_name).replace(" ", "_")
    file_name = f"report_{safe_map}_o{origin_node}_d{destination_node}_k{kappa}_tf{tf}_K{K}_{ts}.txt"
    return out_dir / file_name


def _format_path(path):
    """把节点序列格式化成可读的路径字符串。"""
    return " -> ".join(map(lambda x: str(int(x)), path))


def _build_rfma_graph(base_dir: Path, map_name: str, kappa: float, variance=None):
    """构建 RFMA 使用的 NetworkX 图（边上带 m1..m4）。

    当提供 variance 时，将直接使用该方差向量，以与 FMA baseline
    完全对齐边的分布参数；否则退回到本地的 kappa 生成规则。
    """
    csv_path = (base_dir / get_csv_path(map_name)).as_posix()

    variance_path = None
    if map_names[map_name] == map_names["SiouxFalls"]:
        variance_path = (
            base_dir / "Networks" / "SiouxFalls" / "variance.npy"
        ).as_posix()

    df = Calculator.calc_moments(
        csv_path,
        kappa,
        variance_path=variance_path,
        variance=variance,
        randomize_variance=False,
    )
    return Calculator.df_to_graph(df)


def run_baseline_fma(
    base_dir: Path,
    map_name: str,
    origin_node: int,
    destination_node: int,
    kappa: float,
    tf: float,
    K: int,
):
    """运行原 FMA（paper code），并在函数内打印输出。"""
    map_id = map_names[map_name]
    map_dir = (base_dir / "Networks").as_posix() + "/"

    sys.path.append(str((base_dir.parent / "FMA").resolve()))
    from fma import FMA_MAP, FMA

    mymap = FMA_MAP()
    mymap.generate_real_map(map_id, map_dir, kappa)
    mymap.update_OD([origin_node, destination_node])

    # 提取与 paper code 完全一致的边方差（对角协方差），用于 RFMA 对齐
    variance_vec = np.diag(mymap.cov).reshape(-1)

    T = float(tf * mymap.dij_cost)
    prob_true, g_delay_bound, t_delta, node_path0, _ = FMA(
        mymap, T, K
    ).policy_iteration()

    on_time_lower = 1.0 - float(g_delay_bound)
    node_path = [int(x) + 1 for x in node_path0]

    log(f"\n=== Baseline (paper code: FMA) [{map_name}] ===")
    log(f"OD = {origin_node} -> {destination_node}")
    log(f"T = {T:.6f}")
    log(f"prob_true = {float(prob_true):.6f}")
    log(f"g_delay_bound = {float(g_delay_bound):.6f}")
    log(f"on_time_lower = {on_time_lower:.6f}")
    log(f"time_s = {float(t_delta):.6f}")
    log(f"node_path = {_format_path(node_path)}")

    return {
        "T": T,
        "prob_true": float(prob_true),
        "g_delay_bound": float(g_delay_bound),
        "on_time_lower": float(on_time_lower),
        "time_s": float(t_delta),
        "node_path": node_path,
        # 与 FMA_MAP.generate_real_map 完全一致的边方差，用于 RFMA 图构建
        "variance": variance_vec,
    }


def run_rfma_reproduction(
    base_dir: Path,
    map_name: str,
    origin_node: int,
    destination_node: int,
    T: float,
    kappa: float,
    K: int,
    variance=None,
):
    """运行 RFMA 复现（paper-like wrapper），并在函数内打印输出。

    若提供 variance，则使用与 baseline FMA 相同的边方差，确保同一路径
    的分布参数完全一致。
    """
    G = _build_rfma_graph(base_dir, map_name, kappa, variance=variance)
    policy, metrics, t_delta, path = GPI.fma_solver_paper_like(
        G, origin_node, destination_node, T, K=K
    )

    log(f"\n=== RFMA (paper-like wrapper) [{map_name}] ===")
    log(f"OD = {origin_node} -> {destination_node}")
    log(f"T = {T:.6f}")
    log(f"prob_true = {metrics['on_time_true']:.6f}")
    log(f"g_delay_bound = {metrics['delay_bound']:.6f}")
    log(f"on_time_lower = {metrics['on_time_lower']:.6f}")
    log(f"time_s = {float(t_delta):.6f}")
    log(f"node_path = {_format_path(path)}")

    return {
        "policy": policy,
        "metrics": metrics,
        "time_s": float(t_delta),
        "node_path": path,
    }


if __name__ == "__main__":
    np.random.seed(808)

    map_name = "Winnipeg"
    kappa = 0.3
    tf = 1.05
    K = 100

    origin_node = 1
    destination_node = 300

    base_dir = Path(__file__).resolve().parent
    report_path = _get_report_path(
        base_dir, map_name, origin_node, destination_node, kappa, tf, K
    )

    with open(report_path, "w", encoding="utf-8") as fp:
        _REPORT_FP = fp

        log(f"report_path = {report_path.as_posix()}")
        log(f"map_name = {map_name}")
        log(f"kappa = {kappa}")
        log(f"tf = {tf}")
        log(f"K = {K}")

        baseline = run_baseline_fma(
            base_dir,
            map_name,
            origin_node,
            destination_node,
            kappa,
            tf,
            K,
        )

        rfma = run_rfma_reproduction(
            base_dir,
            map_name,
            origin_node,
            destination_node,
            baseline["T"],
            kappa,
            K,
            variance=baseline["variance"],
        )

        log("\n=== Diff (RFMA reproduction - FMA) ===")
        log(
            f"prob_true_diff = {rfma['metrics']['on_time_true'] - baseline['prob_true']:.6f}"
        )
        log(
            f"g_delay_bound_diff = {rfma['metrics']['delay_bound'] - baseline['g_delay_bound']:.6f}"
        )
        log(
            f"on_time_lower_diff = {rfma['metrics']['on_time_lower'] - baseline['on_time_lower']:.6f}"
        )
