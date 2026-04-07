"""矩计算与 EBE（扩展贝尔曼方程）工具集。

这个文件负责“技术层/数学层”的基础构件：
- 从网络 CSV（From/To/Cost）构造每条边的 1~4 阶原点矩（M1..M4）。这里采用论文常用的近似：
  令边行程时间服从高斯，标准差 sigma = kappa * mean，从而得到闭式的 M2/M3/M4。
- 把 DataFrame 转成带属性的 NetworkX 有向图，边属性为 m1..m4。
- 实现 EBE 的矩聚合：把“当前边 ij 的矩”与“下一节点 j 到终点的矩”合成为“当前节点 i 到终点的矩”。
- 给定一个确定性策略 policy（每个节点只选一个下一跳），评估各节点到终点的 1~4 阶矩。
  为对齐原 FMA 实现，这里优先用线性方程组求解；若遇到奇异矩阵/策略含环导致不可解，则回退到迭代法。

约定：
- 节点编号沿用 CSV 的 From/To。
- policy 是 dict：policy[u] = v，表示在 u 处选择下一跳 v；终点可设为 None。
"""

import pandas as pd
import numpy as np
import networkx as nx


class Calculator:
    """矩计算与策略评估相关的工具类。

    你可以把它理解为 RFMA 的“数学组件层”：
    - calc_moments: 从网络数据构造每条边的 1~4 阶原点矩（对应 paper code 的 link moments）
    - aggregate_moments: 扩展贝尔曼方程（EBE）的矩聚合
    - evaluate_policy_moments: 给定确定性策略，求各节点到终点的矩（线性方程优先，必要时迭代回退）
    """

    @staticmethod
    def calc_moments(
        csv_path,
        kappa=0.3,
        variance_path=None,
        variance=None,
        randomize_variance=True,
    ):
        """从网络 CSV 计算每条边的 1~4 阶原点矩。

        参数：
        - csv_path: 网络文件路径，至少包含列 From/To/Cost
        - kappa: 方差尺度参数
        - variance_path: 可选，npy 文件路径；支持 1d(var) 或 2d(cov)
        - variance: 可选，显式传入每条边的方差（长度应等于边数）
        - randomize_variance: 若未提供 variance，则使用 sigma = kappa * mean * U(0,1)

        返回：
        - df: 在原始列基础上新增 edge_index、M1..M4、variance、sigma
        """
        df = pd.read_csv(csv_path, usecols=["From", "To", "Cost"])
        df["edge_index"] = np.arange(df.shape[0], dtype=int)

        df["M1"] = df["Cost"].astype(float)

        if variance is None and variance_path:
            arr = np.load(variance_path)
            if arr.ndim == 2:
                variance = np.diag(arr)
            else:
                variance = arr.reshape(-1)

        if variance is None:
            if variance_path is None:
                randomize_variance = True

            if randomize_variance:
                sigma = (
                    df["M1"].to_numpy(dtype=float)
                    * float(kappa)
                    * np.random.rand(df.shape[0])
                )
            else:
                sigma = df["M1"].to_numpy(dtype=float) * float(kappa)
            variance = sigma**2
        else:
            variance = np.asarray(variance, dtype=float).reshape(-1)
            if variance.shape[0] != df.shape[0]:
                raise ValueError(
                    f"variance length mismatch: got {variance.shape[0]}, expected {df.shape[0]}"
                )
            sigma = np.sqrt(np.maximum(variance, 0.0))

        df["variance"] = variance
        df["sigma"] = sigma

        df["M2"] = df["M1"] ** 2 + df["variance"]
        df["M3"] = df["M1"] ** 3 + 3 * df["M1"] * df["variance"]
        df["M4"] = (
            df["M1"] ** 4
            + 6 * (df["M1"] ** 2) * df["variance"]
            + 3 * (df["variance"] ** 2)
        )

        return df

    @staticmethod
    def df_to_graph(df):
        """把带 M1..M4 的 DataFrame 转成 NetworkX DiGraph。

        边属性：m1..m4（对应该路段的 1~4 阶原点矩）。
        """
        G = nx.DiGraph()
        for _, row in df.iterrows():
            G.add_edge(
                row["From"],
                row["To"],
                index=int(row.get("edge_index", -1)),
                m1=float(row["M1"]),
                m2=float(row["M2"]),
                m3=float(row["M3"]),
                m4=float(row["M4"]),
                variance=float(row.get("variance", 0.0)),
            )

        # print(f"Graph built: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")
        # sample_edges = list(G.edges(data=True))[:5]
        # if sample_edges:
        #     print("Sample edges:")
        #     for u, v, data in sample_edges:
        #         print(f"  {u} -> {v}: {data}")

        return G

    @staticmethod
    def aggregate_moments(link_moments, next_node_moments):
        """
        实现扩展贝尔曼方程 (EBE)，将当前边(Link)的矩和下一跳节点(Node)的矩合并。

        参数:
        link_moments: tuple (m1, m2, m3, m4) -> 当前路段 ij 的矩
        next_node_moments: tuple (M1, M2, M3, M4) -> 下一跳节点 j 到终点的矩

        返回:
        tuple (M1_new, M2_new, M3_new, M4_new) -> 当前节点 i 到终点的矩
        """
        # 解包数据，方便对应公式
        m1, m2, m3, m4 = link_moments
        M1_next, M2_next, M3_next, M4_next = next_node_moments

        # --- 公式 (3): 一阶矩 ---
        # 简单的线性叠加: Mean(Total) = Mean(Link) + Mean(Rest)
        M1_new = m1 + M1_next

        # --- 公式 (4): 二阶矩 ---
        # 类似于 (a+b)^2 = a^2 + b^2 + 2ab
        # 这里的交叉项是: 2 * Mean(Link) * Mean(Rest)
        M2_new = m2 + M2_next + 2 * m1 * M1_next

        # --- 公式 (5): 三阶矩 ---
        # 类似于 (a+b)^3展开
        M3_new = m3 + M3_next + 3 * m1 * M2_next + 3 * m2 * M1_next

        # --- 公式 (6): 四阶矩 ---
        # 类似于 (a+b)^4展开
        M4_new = m4 + M4_next + 4 * m3 * M1_next + 6 * m2 * M2_next + 4 * m1 * M3_next

        return M1_new, M2_new, M3_new, M4_new

    @staticmethod
    def _policy_nodes_reaching_destination(G, policy, destination):
        """找出在当前策略下能到达终点的节点集合。

        目的：线性方程解只对“能走到终点且不陷入策略环”的节点子集有意义。
        - 若某个节点在策略链上形成环，则视为不可达（否则 (I-P) 不可逆/无唯一解）。
        """
        state = {}
        reaches = {}

        def dfs(u):
            """沿策略指针向前递归，判断 u 是否能到达 destination，并检测策略环。"""
            if u == destination:
                reaches[u] = True
                return True
            if u in state:
                return reaches.get(u, False)

            state[u] = 1
            v = policy.get(u)
            if v is None or not G.has_edge(u, v):
                reaches[u] = False
            elif state.get(v) == 1:
                # 策略链上检测到环：视为无法到达终点（避免线性系统奇异/发散）
                reaches[u] = False
            else:
                reaches[u] = dfs(v)

            state[u] = 2
            return reaches[u]

        for node in G.nodes():
            if node not in state:
                dfs(node)

        active = {n for n, ok in reaches.items() if ok}
        active.add(destination)
        return active

    @staticmethod
    def evaluate_policy_moments(G, policy, destination):
        """用线性方程组求解策略对应的各节点矩（对齐原 FMA 实现）。

        思路：策略确定后，每个节点只有一个下一跳，因此可写成：
        - 设 P 为策略诱导的转移矩阵（每行最多一个 1），则 (I - P) * M1 = m1
        - 更高阶矩同理，只是右端项会依赖“下一节点”的低阶矩

        备注：如果遇到数值问题（例如策略里存在环导致 A 奇异），会自动回退到迭代版。
        """
        active_nodes = Calculator._policy_nodes_reaching_destination(
            G, policy, destination
        )
        if not active_nodes:
            return {destination: (0.0, 0.0, 0.0, 0.0)}

        nodes = sorted(active_nodes)
        idx = {n: i for i, n in enumerate(nodes)}
        n = len(nodes)

        next_idx = -np.ones(n, dtype=int)
        link_m1 = np.zeros(n)
        link_m2 = np.zeros(n)
        link_m3 = np.zeros(n)
        link_m4 = np.zeros(n)
        P = np.zeros((n, n))

        for u in nodes:
            if u == destination:
                continue
            v = policy.get(u)
            if v is None or v not in idx or not G.has_edge(u, v):
                continue

            ui = idx[u]
            vi = idx[v]
            next_idx[ui] = vi
            edge = G[u][v]
            link_m1[ui] = float(edge["m1"])
            link_m2[ui] = float(edge["m2"])
            link_m3[ui] = float(edge["m3"])
            link_m4[ui] = float(edge["m4"])
            P[ui, vi] = 1.0

        A = np.eye(n) - P
        mask = next_idx >= 0

        try:
            # M1: (I-P)M1 = m1
            M1 = np.linalg.solve(A, link_m1)

            # M2: (I-P)M2 = m2 + 2*m1*M1(next)
            b2 = link_m2.copy()
            b2[mask] += 2.0 * link_m1[mask] * M1[next_idx[mask]]
            M2 = np.linalg.solve(A, b2)

            # M3: (I-P)M3 = m3 + 3*m1*M2(next) + 3*m2*M1(next)
            b3 = link_m3.copy()
            b3[mask] += (
                3.0 * link_m1[mask] * M2[next_idx[mask]]
                + 3.0 * link_m2[mask] * M1[next_idx[mask]]
            )
            M3 = np.linalg.solve(A, b3)

            # M4: (I-P)M4 = m4 + 4*m3*M1(next) + 6*m2*M2(next) + 4*m1*M3(next)
            b4 = link_m4.copy()
            b4[mask] += (
                4.0 * link_m3[mask] * M1[next_idx[mask]]
                + 6.0 * link_m2[mask] * M2[next_idx[mask]]
                + 4.0 * link_m1[mask] * M3[next_idx[mask]]
            )
            M4 = np.linalg.solve(A, b4)
        except np.linalg.LinAlgError:
            return Calculator.evaluate_policy_moments_iterative(G, policy, destination)

        return {
            node: (
                float(M1[idx[node]]),
                float(M2[idx[node]]),
                float(M3[idx[node]]),
                float(M4[idx[node]]),
            )
            for node in nodes
        }

    @staticmethod
    def evaluate_policy_moments_iterative(
        G, policy, destination, max_iter=100, tol=1e-5
    ):
        """迭代版策略评估（回退方案）。

        用 aggregate_moments 做固定点迭代，优点是实现直观；缺点是可能收敛慢、且对含环策略不稳。
        """
        node_moments = {node: (0.0, 0.0, 0.0, 0.0) for node in G.nodes()}

        for k in range(max_iter):
            delta = 0.0
            new_node_moments = node_moments.copy()

            for i in G.nodes():
                if i == destination:
                    new_node_moments[i] = (0.0, 0.0, 0.0, 0.0)
                    continue
                if i not in policy:
                    continue

                j = policy[i]
                if j is None or not G.has_edge(i, j):
                    continue

                edge_data = G[i][j]
                link_moments = (
                    edge_data["m1"],
                    edge_data["m2"],
                    edge_data["m3"],
                    edge_data["m4"],
                )

                next_moments = node_moments[j]
                updated_moments = Calculator.aggregate_moments(
                    link_moments, next_moments
                )

                diff = abs(updated_moments[0] - node_moments[i][0])
                delta = max(delta, diff)
                new_node_moments[i] = updated_moments

            node_moments = new_node_moments
            if delta < tol:
                print(f"Policy moments evaluation converged at iteration {k}")
                break

        return node_moments


if __name__ == "__main__":
    df = Calculator.calc_moments("./Networks/SiouxFalls/SiouxFalls_network.csv")
    G = Calculator.df_to_graph(df)

    # 假设我们要去节点 13
    destination = 13
    # 这是一个随便写的策略，实际应该用最短路算法生成
    test_policy = {1: 3, 3: 4, 4: 11, 11: 14, 14: 13}

    # 运行策略评估
    final_moments = Calculator.evaluate_policy_moments(G, test_policy, destination)

    # 查看起点的总矩
    print("Node 1 to Dest moments:", final_moments[1])
