"""FMA 概率估算模块（上界/下界计算）。

给定一条路径（或策略评估得到的“从节点到终点”的路径分布）对应的 1~4 阶原点矩：
- M1, M2, M3, M4（分别为 E[G], E[G^2], E[G^3], E[G^4]）
以及时间预算 T，本模块计算“延误概率”的上界：P(G > T)。

核心步骤：
1) Z-转换：令 Z = G - T，把 G 的矩换算成 Z 的矩（对应论文公式 (8)-(11)）。
2) 分段上界：按论文给出的 5 种条件（Condition 1-5）套用闭式公式，返回 P(Z>=0) 的上界。

注意：返回的是延误概率上界，因此准点概率的下界为 1 - delay_prob。
"""

import math
import numpy as np


def _normal_cdf(x, mean, std):
    """标准正态分布 CDF 的数值实现（不依赖 SciPy）。

    参数：
    - x: 自变量
    - mean/std: 正态分布参数

    返回：
    - P(X <= x)

    备注：
    - 使用 erf 计算；当 std<=0 时按退化分布处理。
    """
    if std <= 0:
        return 1.0 if x >= mean else 0.0
    z = (x - mean) / (std * math.sqrt(2.0))
    return 0.5 * (1.0 + math.erf(z))


def calculate_gaussian_on_time_probability(path_moments, T, epsilon=1e-12):
    """在（近似）高斯模型下，计算准点到达概率 P(G <= T)。

    输入是路径总行程时间 G 的原点矩：
    - M1 = E[G]
    - M2 = E[G^2]

    做法：
    - 由 Var(G) = M2 - M1^2 计算标准差
    - 用正态分布 CDF 计算 P(G <= T)

    注意：
    - 该概率用于与 paper code 的 evaluation.py 对齐对比。
    - 当协方差只有对角（独立边）时，本实现与源码的 mu_sum / cov_sum 等价。
    """
    M1, M2, _, _ = path_moments
    var = float(M2) - float(M1) ** 2
    var = max(var, 0.0)
    std = math.sqrt(var + epsilon)
    return float(_normal_cdf(float(T), float(M1), std))


def calculate_sota_probability(path_moments, T, epsilon=1e-6):
    """计算延误概率上界（SOTA bound）。

    参数：
    - path_moments: (M1, M2, M3, M4)，路径总行程时间 G 的 1~4 阶原点矩
    - T: 时间预算
    - epsilon: 数值稳定用的容差

    返回：
    - delay_prob: 延误概率的上界 P(G > T)（数值会被截断在 [0,1]）
    """
    M1, M2, M3, M4 = path_moments

    # --- 1. Z-转换 (The Z-Conversion Module) ---
    # 我们关心的是延误量 Z = G - T 是否 >= 0
    # 根据公式 (8) - (11) 计算 Z 的矩

    # Eq. (8)
    MZ1 = M1 - T

    # Eq. (9)
    MZ2 = M2 - 2 * T * M1 + T**2

    # Eq. (10)
    MZ3 = M3 - 3 * T * M2 + 3 * (T**2) * M1 - T**3

    # Eq. (11)
    MZ4 = M4 - 4 * T * M3 + 6 * (T**2) * M2 - 4 * (T**3) * M1 + T**4

    # --- 2. 准备判别参数 ---

    # 论文中要求 M2(Z) > M1(Z)^2，否则分母为0或根号下为负
    # 实际上 M2 - M1^2 就是方差，方差通常 > 0。
    # 如果方差极小(确定性路径)，直接判断均值即可。
    variance = MZ2 - MZ1**2
    if variance < epsilon:
        # 方差近似为0，退化为确定性判断
        if M1 > T:
            return 1.0  # 肯定超时
        else:
            return 0.0  # 肯定准时

    # 参数 a (Eq. 15)
    # 这里的分子 M4 - M2^2 理论上也应该 >= 0 (Jensen不等式等性质)
    numerator_a = MZ4 - MZ2**2
    if numerator_a < 0:
        numerator_a = 0  # 数值修正

    a_param = np.sqrt(numerator_a / variance)

    # 参数 V_min (Eq. 16)
    # 注意公式里的 sqrt(3)
    sqrt3 = np.sqrt(3)
    term1 = (sqrt3 - 1) * MZ2
    term2 = ((7 - 4 * sqrt3) / 4) * (MZ1**2)
    # term2 应该是加在 term1 里面开根号

    # 仔细检查 Eq. 16: V_min = sqrt(...) + ...
    inner_sqrt = term1 + term2
    if inner_sqrt < 0:
        inner_sqrt = 0

    V_min = np.sqrt(inner_sqrt) + ((2 - sqrt3) / 2) * MZ1

    # 辅助判断比率
    ratio_42 = MZ4 / (MZ2**2 + epsilon)  # M4 / M2^2
    ratio_21 = MZ2 / (MZ1**2 + epsilon)  # M2 / M1^2

    # --- 3. 五种条件判断 (Conditions 1-5) ---
    # 论文 Eq. (17) - (21)
    # 我们计算的是 delay_prob (超时概率的上界)

    delay_prob = 1.0  # 默认最坏情况

    # 容差处理，判断 == 0
    is_M1_zero = abs(MZ1) < epsilon

    # --- Condition 1 ---
    # M1(Z) = 0 且 M4/M2^2 >= (3*sqrt(3) - 3)/2 (~1.098)
    threshold_c1 = (3 * sqrt3 - 3) / 2
    if is_M1_zero and ratio_42 >= threshold_c1:
        # Eq. (17)
        # 注意：论文 Eq. 17 写的是 1 - ...，但后面又说这是上界。
        # 实际上 FMA 原文是 P(Z>=0) <= ...
        # 公式: 1 - (2sqrt3 - 3) * (M2^2 / M4)
        term = (2 * sqrt3 - 3) * (MZ2**2) / (MZ4 + epsilon)
        delay_prob = 1.0 - term

    # --- Condition 2 ---
    # M1(Z) = 0 且 M4/M2^2 <= (3*sqrt(3) - 3)/2
    elif is_M1_zero and ratio_42 < threshold_c1:
        # Eq. (18)
        # 1/2 + sqrt(1/4 - 1/(3 + M4/M2^2))
        term_denom = 3 + ratio_42
        inside_sqrt = 0.25 - 1.0 / term_denom
        if inside_sqrt < 0:
            inside_sqrt = 0
        delay_prob = 0.5 + np.sqrt(inside_sqrt)

    # --- Condition 3 ---
    # M4/M2^2 >= M2/M1^2
    elif not is_M1_zero and ratio_42 >= ratio_21:
        # Eq. (19)
        if MZ1 < 0:  # 均值小于预算，大概率准时，延误概率小
            # 1 - M1^2 / M2
            delay_prob = 1.0 - (MZ1**2) / (MZ2 + epsilon)
        else:  # 均值大于预算，大概率延误
            delay_prob = 1.0

    # --- Condition 4 ---
    # M4/M2^2 < M2/M1^2 且 a >= (sqrt(3)-1)/2 * V_min
    elif (
        not is_M1_zero and ratio_42 < ratio_21 and a_param >= ((sqrt3 - 1) / 2) * V_min
    ):
        # Condition 4 需要计算一个 sup(...)；原 FMA 代码做法是：
        # 先解一元三次方程（由论文推导得到的驻点条件），取正实根作为候选 v。
        coeff = [-MZ1, 3 * MZ2, 0, -2 * MZ4]
        roots = np.roots(coeff)
        roots = roots[np.isreal(roots)].real
        roots = roots[roots > epsilon]

        if roots.size == 0:
            term_num = a_param + 2 * MZ1
            term_denom_sq = 4 * MZ2 + a_param**2 + 4 * MZ1 * a_param
            if term_denom_sq < 0:
                term_denom_sq = epsilon
            delay_prob = 0.5 + 0.5 * term_num / np.sqrt(term_denom_sq)
        else:
            # 在候选 v 上计算 sup：
            # sup_v>0 f(v) = max_v (-2*MZ1/v + 3*MZ2/v^2 - MZ4/v^4)
            vals = -2.0 * MZ1 / roots + 3.0 * MZ2 / (roots**2) - MZ4 / (roots**4)
            sup = float(np.max(vals))
            delay_prob = 1.0 - (4.0 / 9.0) * (2.0 * sqrt3 - 3.0) * sup

    # --- Condition 5 ---
    # M4/M2^2 < M2/M1^2 且 a <= ... (同上)
    else:
        # Eq. (21)
        term_num = a_param + 2 * MZ1
        term_denom_sq = 4 * MZ2 + a_param**2 + 4 * MZ1 * a_param
        if term_denom_sq < 0:
            term_denom_sq = epsilon
        delay_prob = 0.5 + 0.5 * term_num / np.sqrt(term_denom_sq)

    # 概率必须在 [0, 1] 之间
    return np.clip(delay_prob, 0.0, 1.0)


if __name__ == "__main__":
    # 测试用例
    MZ1 = 1.0  # 均值
    MZ2 = 2.0  # 方差
    MZ3 = 3.0  # 三阶矩
    MZ4 = 10.0  # 四阶矩
    a_param = 2.0  # 预算参数

    # 计算上界
    upper_bound = calculate_sota_probability((MZ1, MZ2, MZ3, MZ4), a_param)
    print(f"Upper Bound Delay Probability: {upper_bound:.4f}")
