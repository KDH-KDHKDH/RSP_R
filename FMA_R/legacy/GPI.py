"""策略迭代主流程（paper-like）。

这个文件负责“策略层”的逻辑：
- 初始化策略：用 m1（均值）做权重的最短路树（LET）
- 策略评估：给定策略 policy，计算各节点到终点的 1~4 阶原点矩
- 策略改进：模仿 paper code 的随机策略变体搜索（仅在当前策略路径上随机替换下一跳）

约定：
- policy 是 dict：policy[u] = v，表示在节点 u 下一步走向 v；终点的下一跳为 None。
- 图 G 的边属性包含 m1..m4（来自 calculator.calc_moments + calculator.df_to_graph）。
"""

import time

import networkx as nx
import numpy as np

from calculator import Calculator
import estimator as est


def initialize_policy_let(G, destination):
    """用 LET（Least Expected Time）初始化策略。

    做法：对每个节点 u，求 u 到 destination 的 m1 最短路，并把下一跳写入 policy。

    返回：
    - policy: dict[u] = v（终点为 None）
    """
    # 使用 m1 (平均时间) 作为权重
    try:
        # nx.shortest_path 返回的是 [node1, node2, ..., destination]
        nx.shortest_path(G, target=destination, weight="m1")

        # 将路径列表转换为策略字典: {当前节点: 下一跳节点}
        # 注意：这里我们只定义了最短路上的节点策略。
        # 对于不在最短路上的节点，可以初始化为指向任意邻居，或者也在图中倒推计算。
        # 为了健壮性，我们计算所有节点到终点的最短路。

        policy = {}
        # 计算所有节点到 destination 的最短路
        # nx.shortest_path 如果不指定 source，会返回 {source: [path]}
        all_paths = nx.shortest_path(G, target=destination, weight="m1")

        for node, path in all_paths.items():
            if node == destination:
                policy[node] = None  # 终点没有下一跳
            elif len(path) > 1:
                policy[node] = path[1]  # path[0]是node自己，path[1]是下一跳

        return policy

    except nx.NetworkXNoPath:
        print(f"No path to {destination}")
        return {}


def fma_solver(G, origin, destination, T, max_iter=50):
    """FMA 求解器兼容入口。

    为保持对外接口不变，本函数当前等价于 paper-like 求解器：
    - max_iter 对齐为 K（随机策略变体次数）

    返回：
    - policy: 最终策略 dict
    - metrics: 起点处指标（delay_bound / on_time_lower / on_time_true）
    - t_delta: 运行耗时（秒）
    - final_path: 最终策略下的节点路径（用于打印对比）
    """
    return fma_solver_paper_like(G, origin, destination, T, K=max_iter)


def _retrieve_policy_path(policy, origin, destination, max_hops=10000):
    """从策略字典中提取一条“确定性策略路径”。

    说明：
    - policy[u] = v 表示在节点 u 下一步走向 v；若为 None 或缺失则视为断路。
    - 本函数用于调试/对比输出，以及 paper-like 外壳中判断去环与去重。

    返回：
    - path: 节点序列（包含 origin，若成功则以 destination 结尾）
    - ok: 是否成功到达 destination 且未检测到环/断路
    """
    path = [origin]
    seen = {origin}
    curr = origin

    for _ in range(max_hops):
        if curr == destination:
            return path, True

        nxt = policy.get(curr)
        if nxt is None:
            return path, False

        path.append(nxt)
        if nxt in seen:
            return path, False
        seen.add(nxt)
        curr = nxt

    return path, False


def _policy_metrics(G, policy, origin, destination, T):
    """计算给定策略在起点处的关键指标（用于与源码对齐输出）。

    指标解释：
    - delay_bound: 延误概率上界 g = P(G > T) 的上界（SOTA bound）。
    - on_time_lower: 准点概率下界 1 - delay_bound。
    - on_time_true: 在“独立高斯”假设下，用 (M1,M2) 推出的真实准点概率（正态 CDF）。

    备注：
    - 这里的 on_time_true 用于对齐源码 evaluation.py 的解析概率（在协方差仅对角时等价）。
    """
    node_moments = Calculator.evaluate_policy_moments(G, policy, destination)
    origin_m = node_moments.get(origin)
    if origin_m is None:
        return {
            "delay_bound": 1.0,
            "on_time_lower": 0.0,
            "on_time_true": 0.0,
            "origin_moments": None,
        }

    delay_bound = float(est.calculate_sota_probability(origin_m, T))
    on_time_lower = 1.0 - delay_bound
    on_time_true = float(est.calculate_gaussian_on_time_probability(origin_m, T))
    return {
        "delay_bound": delay_bound,
        "on_time_lower": on_time_lower,
        "on_time_true": on_time_true,
        "origin_moments": origin_m,
    }


def fma_solver_paper_like(G, origin, destination, T, K=100, max_attempts=100):
    """复刻 paper code 外壳的 FMA 求解器（最小对齐版）。

    机制：
    - 初始化策略为 LET
    - 每轮只在“当前策略路径”上随机选一个节点，随机替换其下一跳
    - 做可达性检查 + 去环 + explored 去重；评估更优则接受

    返回：
    - policy: 最终策略 dict
    - metrics: 起点处指标（delay_bound / on_time_lower / on_time_true）
    - t_delta: 运行耗时（秒）
    - final_path: 最终策略下的节点路径（用于打印对比）
    """
    t1 = time.perf_counter()

    policy = initialize_policy_let(G, destination)
    path, ok = _retrieve_policy_path(policy, origin, destination)
    explored = {tuple(path)} if ok else set()

    best = _policy_metrics(G, policy, origin, destination, T)
    best_delay = best["delay_bound"]

    for _ in range(int(K)):
        curr_path, ok = _retrieve_policy_path(policy, origin, destination)
        if not ok or len(curr_path) < 2:
            break

        new_policy = None

        for _ in range(int(max_attempts)):
            random_node_idx = int(np.random.choice(len(curr_path) - 1))
            u = curr_path[random_node_idx]
            out_neighbors = list(G.successors(u))
            if not out_neighbors:
                continue

            v = out_neighbors[int(np.random.choice(len(out_neighbors)))]
            if v == curr_path[random_node_idx + 1]:
                continue

            try:
                nx.shortest_path_length(G, source=v, target=destination, weight="m1")
            except nx.NetworkXNoPath:
                continue

            candidate = dict(policy)
            candidate[u] = v
            candidate[destination] = None

            candidate_path, ok2 = _retrieve_policy_path(candidate, origin, destination)
            if not ok2:
                continue
            if tuple(candidate_path) in explored:
                continue

            explored.add(tuple(candidate_path))
            new_policy = candidate
            break

        if new_policy is None:
            break

        metrics = _policy_metrics(G, new_policy, origin, destination, T)
        if metrics["delay_bound"] < best_delay:
            policy = new_policy
            best_delay = metrics["delay_bound"]

    t_delta = time.perf_counter() - t1
    final_path, _ = _retrieve_policy_path(policy, origin, destination)
    final_metrics = _policy_metrics(G, policy, origin, destination, T)

    return policy, final_metrics, t_delta, final_path
