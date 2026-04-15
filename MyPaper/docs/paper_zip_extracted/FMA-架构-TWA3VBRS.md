# FMA 架构

## <span style="color: rgb(31, 31, 31);">扩展贝尔曼方程 (EBE)</span>

**<span style="color: rgb(31, 31, 31);">扩展贝尔曼方程 (Extended Bellman Equation, EBE)</span>**<span style="color: rgb(31, 31, 31);"> 是 FMA 算法的数学核心，也是这篇论文最关键的理论贡献之一。</span>

<span style="color: rgb(31, 31, 31);">传统的贝尔曼方程（如 Dijkstra 或 Bellman-Ford 算法中使用的）只处理“平均值”（一阶矩），即 $Cost(i) = Cost(i \to j) + Cost(j)$。</span>

<span style="color: rgb(31, 31, 31);">而 EBE 的核心在于：</span>**<span style="color: rgb(31, 31, 31);">它将这种递归关系推广到了高阶矩（二阶、三阶、四阶），从而能够捕捉路径的“风险”（波动性）和“长尾效应”（极端延误）。</span>**

### <span style="color: rgb(31, 31, 31);">1. 核心数学原理：矩的“拼积木”</span>

<span style="color: rgb(31, 31, 31);">在 FMA 算法中，我们假设：</span>

*   <span style="color: rgb(31, 31, 31);">$G^{\pi}(i)$ 是从当前节点 $i$ 出发，遵循策略 $\pi$，到达终点的总行程时间（随机变量）。</span>
*   <span style="color: rgb(31, 31, 31);">$c_{ij}$ 是当前路段 $i \to j$ 的行程时间（随机变量）。</span>
*   <span style="color: rgb(31, 31, 31);">两者关系：$G^{\pi}(i) = c_{ij} + G^{\pi}(j)$ 。</span>

<span style="color: rgb(31, 31, 31);">EBE 的目标是计算总时间 $G^{\pi}(i)$ 的 $k$ 阶原点矩 $M_k^{\pi}(i) = \mathbb{E}[(G^{\pi}(i))^k]$。</span>

<span style="color: rgb(31, 31, 31);">利用二项式定理 $(a+b)^n = \sum \binom{n}{k} a^k b^{n-k}$，我们可以推导出各阶矩的递归公式。</span>**<span style="color: rgb(31, 31, 31);">关键假设是：路段行程时间 $c_{ij}$ 与后续路径时间 $G^{\pi}(j)$ 是相互独立的</span>**<span style="color: rgb(31, 31, 31);">。</span>

#### **<span style="color: rgb(31, 31, 31);">一阶矩 (均值, Mean)</span>**

这是我们最熟悉的线性加法：

$$
M_1^{\pi}(i) = \mathbb{E}[c_{ij} + G^{\pi}(j)] = M_1^{ij} + M_1^{\pi}(j)
$$

*   **<span style="color: rgb(31, 31, 31);">含义</span>**<span style="color: rgb(31, 31, 31);">：总平均时间 = 当前路段平均时间 + 剩余路段平均时间 。</span>

#### **<span style="color: rgb(31, 31, 31);">二阶矩 (方差的基础, Variance-related)</span>**

这里开始出现非线性交叉项：

$$
M_2^{\pi}(i) = \mathbb{E}[(c_{ij} + G^{\pi}(j))^2] = \mathbb{E}[c_{ij}^2 + G^{\pi}(j)^2 + 2c_{ij}G^{\pi}(j)]
$$

$$
M_2^{\pi}(i) = M_2^{ij} + M_2^{\pi}(j) + \mathbf{2 M_1^{ij} M_1^{\pi}(j)}
$$

*   **<span style="color: rgb(31, 31, 31);">注意</span>**<span style="color: rgb(31, 31, 31);">：那一项 $\mathbf{2 M_1^{ij} M_1^{\pi}(j)}$ 就是交叉项。这意味着，要算二阶矩，必须先知道一阶矩 。</span>

#### **<span style="color: rgb(31, 31, 31);">三阶矩 (偏度, Skewness-related)</span>**

$$
M_3^{\pi}(i) = M_3^{ij} + M_3^{\pi}(j) + \mathbf{3 M_1^{ij} M_2^{\pi}(j) + 3 M_2^{ij} M_1^{\pi}(j)}
$$

*   **<span style="color: rgb(31, 31, 31);">含义</span>**<span style="color: rgb(31, 31, 31);">：利用了 $(a+b)^3 = a^3 + b^3 + 3ab^2 + 3a^2b$ 展开 。</span>

#### **<span style="color: rgb(31, 31, 31);">四阶矩 (峰度, Kurtosis-related)</span>**

这是 FMA 的最高阶：

$$
M_4^{\pi}(i) = M_4^{ij} + M_4^{\pi}(j) + \mathbf{4 M_3^{ij} M_1^{\pi}(j) + 6 M_2^{ij} M_2^{\pi}(j) + 4 M_1^{ij} M_3^{\pi}(j)}
$$

*   **<span style="color: rgb(31, 31, 31);">含义</span>**<span style="color: rgb(31, 31, 31);">：利用了 $(a+b)^4$ 展开。计算它需要依赖前三阶的所有信息 。</span>

***

### <span style="color: rgb(31, 31, 31);">2. 代码实现对照</span>

`calculator.py` 中的 `aggregate_moments` 函数。

```
@staticmethod
def aggregate_moments(link_moments, next_node_moments):
    """
    实现扩展贝尔曼方程 (EBE)，将当前边(Link)的矩和下一跳节点(Node)的矩合并。
    对应论文公式 (3) - (6)。
    """
    # 解包数据：m代表当前边(link)，M代表剩余路径(next_node)
    m1, m2, m3, m4 = link_moments
    M1_next, M2_next, M3_next, M4_next = next_node_moments

    # --- 公式 (3): 一阶矩 ---
    # 对应论文 Eq. 3: M1(i) = m1 + M1(j)
    M1_new = m1 + M1_next

    # --- 公式 (4): 二阶矩 ---
    # 对应论文 Eq. 4: M2(i) = m2 + M2(j) + 2*m1*M1(j)
    # 这里的 2 * m1 * M1_next 就是那个关键的交叉项
    M2_new = m2 + M2_next + 2 * m1 * M1_next

    # --- 公式 (5): 三阶矩 ---
    # 对应论文 Eq. 5
    M3_new = m3 + M3_next + 3 * m1 * M2_next + 3 * m2 * M1_next

    # --- 公式 (6): 四阶矩 ---
    # 对应论文 Eq. 6
    M4_new = m4 + M4_next + 4 * m3 * M1_next + 6 * m2 * M2_next + 4 * m1 * M3_next

    return M1_new, M2_new, M3_new, M4_new
```

### <span style="color: rgb(31, 31, 31);">3. 如何求解整个网络的 EBE？</span>

<span style="color: rgb(31, 31, 31);">知道了单个节点的递归公式后，如何算出全图中每个节点到终点的矩呢？论文和代码提供了两种思路。</span>

#### **<span style="color: rgb(31, 31, 31);">思路 A：迭代法 (Algorithm 1 in Paper)</span>**

<span style="color: rgb(31, 31, 31);">这就像经典的 Value Iteration。</span>

1.  <span style="color: rgb(31, 31, 31);">初始化所有节点的矩为 0。</span>

2.  <span style="color: rgb(31, 31, 31);">不断扫描所有节点，利用 </span>`aggregate_moments` 更新 <span style="color: rgb(31, 31, 31);"><span class="math">$M(i)$</span></span>。

3.  <span style="color: rgb(31, 31, 31);">直到数值不再变化（收敛）。</span>

*   **<span style="color: rgb(31, 31, 31);">对应代码</span>**<span style="color: rgb(31, 31, 31);">：</span>`calculator.py` 中的 `evaluate_policy_moments_iterative`。

*   <span style="color: rgb(31, 31, 31);">[cite_start]</span>**<span style="color: rgb(31, 31, 31);">论文依据</span>**<span style="color: rgb(31, 31, 31);">：Algorithm 1 。</span>

#### **<span style="color: rgb(31, 31, 31);">思路 B：线性方程组法 (代码中的优化)</span>**

这是代码对论文的一个重要工程优化。

对于一个固定的确定性策略 $\pi$（每个节点只有一个下一跳），整个系统的矩关系其实是一组线性方程。

以一阶矩为例：<span style="color: rgb(31, 31, 31);"><span class="math">$M_1(i) - M_1(\pi(i)) = m_1(i, \pi(i))$</span></span>

写成矩阵形式就是：<span style="color: rgb(31, 31, 31);"><span class="math">$(I - P) \mathbf{M}_1 = \mathbf{m}_1$</span></span>

其中 $P$ 是策略转移矩阵。

<span style="color: rgb(31, 31, 31);">代码 </span>`evaluate_policy_moments` 直接解这个线性方程：

1.  <span style="color: rgb(31, 31, 31);">解一阶矩：<span class="math">$M_1 = (I-P)^{-1} m_1$</span></span>
2.  <span style="color: rgb(31, 31, 31);">解二阶矩：<span class="math">$M_2 = (I-P)^{-1} (m_2 + 2 m_1 \odot M_1)$</span></span>
3.  <span style="color: rgb(31, 31, 31);">依此类推...</span>

<span style="color: rgb(31, 31, 31);">这种方法通常比迭代法更快且更精确。</span>

### <span style="color: rgb(31, 31, 31);">4. EBE 的物理意义总结</span>

*   **<span style="color: rgb(31, 31, 31);">M1 (Bellman Eq)</span>**<span style="color: rgb(31, 31, 31);">：你只知道从 A 到 B </span>**<span style="color: rgb(31, 31, 31);">平均</span>**<span style="color: rgb(31, 31, 31);">要 30 分钟。</span>

*   **<span style="color: rgb(31, 31, 31);">M2 (EBE-2)</span>**<span style="color: rgb(31, 31, 31);">：你知道平均 30 分钟，而且</span>**<span style="color: rgb(31, 31, 31);">波动</span>**<span style="color: rgb(31, 31, 31);">很大（比如标准差 10 分钟）。</span>

*   **<span style="color: rgb(31, 31, 31);">M3 (EBE-3)</span>**<span style="color: rgb(31, 31, 31);">：你知道波动是</span>**<span style="color: rgb(31, 31, 31);">偏向</span>**<span style="color: rgb(31, 31, 31);">哪边的（比如经常早到，还是经常严重晚点）。</span>

*   **<span style="color: rgb(31, 31, 31);">M4 (EBE-4)</span>**<span style="color: rgb(31, 31, 31);">：你知道发生</span>**<span style="color: rgb(31, 31, 31);">极端</span>**<span style="color: rgb(31, 31, 31);">黑天鹅事件（比如堵车 2 小时）的概率有多大。</span>

<span style="color: rgb(31, 31, 31);">EBE 就是那个负责把这一连串复杂的概率特征，沿着路径像滚雪球一样精确算出来的数学工具。</span>

***

## <span style="color: rgb(31, 31, 31);">概率上界估算 (FMA Probability Bound)</span>

**<span style="color: rgb(31, 31, 31);">FMA 概率估算 (Probability Bound)</span>**<span style="color: rgb(31, 31, 31);"> 是整个算法的“裁判”环节。在算出 Z 变量的四个矩后，这部分负责根据一套严格的数学不等式，裁定出“延误概率最高是多少”。</span>

<span style="color: rgb(31, 31, 31);">这一步的理论核心在于：我们不知道分布的确切形状，但已知它的前四阶矩。FMA 理论（基于论文参考文献 [47]）证明了，对于任何满足这四个矩的分布，其尾部概率 $P(Z \ge 0)$ 都有一个无法逾越的</span>**<span style="color: rgb(31, 31, 31);">紧致上界 (Tight Upper Bound)</span>**<span style="color: rgb(31, 31, 31);">。</span>

### <span style="color: rgb(31, 31, 31);">1. 预计算核心参数 (Preparation)</span>

<span style="color: rgb(31, 31, 31);">在进入分支判断前，论文定义了两个辅助参数 $a$ 和 $V_{min}$，用来划分不同的分布形态。</span>

*   **<span style="color: rgb(31, 31, 31);">论文依据</span>**<span style="color: rgb(31, 31, 31);">：Section IV-C, Eq. (15) - (16) 。</span>

*   **<span style="color: rgb(31, 31, 31);">代码对应</span>**<span style="color: rgb(31, 31, 31);">：</span>`estimator.py` -> `calculate_sota_probability`

#### **<span style="color: rgb(31, 31, 31);">参数 $a$ (Eq. 15)</span>**

$$
a = \sqrt{\frac{M_4(Z) - M_2^2(Z)}{M_2(Z) - M_1^2(Z)}}
$$

这个参数反映了分布的“峰度”相对于“方差”的比例。

<span style="color: rgb(68, 71, 70);">Python</span>

```
# estimator.py
# 对应 Eq. 15
numerator_a = MZ4 - MZ2**2
if numerator_a < 0: numerator_a = 0  # 修正数值误差
variance = MZ2 - MZ1**2
a_param = np.sqrt(numerator_a / variance)
```

#### **<span style="color: rgb(31, 31, 31);">参数 $V_{min}$ (Eq. 16)</span>**

$$
V_{min} = \sqrt{(\sqrt{3}-1)M_2(Z) + \frac{7-4\sqrt{3}}{4}M_1^2(Z)} + \frac{2-\sqrt{3}}{2}M_1(Z)
$$

这是一个几何边界参数，用于辅助判断。

<span style="color: rgb(68, 71, 70);">Python</span>

```
# estimator.py
# 对应 Eq. 16，代码非常细致地还原了系数
sqrt3 = np.sqrt(3)
term1 = (sqrt3 - 1) * MZ2
term2 = ((7 - 4 * sqrt3) / 4) * (MZ1**2)
inner_sqrt = term1 + term2
V_min = np.sqrt(inner_sqrt) + ((2 - sqrt3) / 2) * MZ1
```

***

### <span style="color: rgb(31, 31, 31);">2. 五大判别条件 (The 5 Conditions)</span>

<span style="color: rgb(31, 31, 31);">这是 FMA 最精彩的部分。根据矩的不同特征，分布被划分为 5 种情况，每种情况有不同的上界公式。</span>

#### **<span style="color: rgb(31, 31, 31);">Condition 1: 均值为 0 且峰度极大</span>**

*   <span style="color: rgb(31, 31, 31);">理论 (Eq. 17)：当 $M_1(Z)=0$ 且 $\frac{M_4}{M_2^2} \ge \frac{3\sqrt{3}-3}{2}$ 时：</span>

    $$
    P(Z \ge 0) \le 1 - (2\sqrt{3}-3) \frac{M_2^2(Z)}{M_4(Z)}
    $$

*   **<span style="color: rgb(31, 31, 31);">代码实现</span>**<span style="color: rgb(31, 31, 31);">：</span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    # estimator.py
    threshold_c1 = (3 * sqrt3 - 3) / 2
    if is_M1_zero and ratio_42 >= threshold_c1:
        term = (2 * sqrt3 - 3) * (MZ2**2) / (MZ4 + epsilon)
        delay_prob = 1.0 - term
    ```

    > **<span style="color: rgb(31, 31, 31);">解读</span>**<span style="color: rgb(31, 31, 31);">：这种情况对应“均值刚好卡在预算线上，且长尾效应很强”。</span>

#### **<span style="color: rgb(31, 31, 31);">Condition 2: 均值为 0 且峰度较小</span>**

*   <span style="color: rgb(31, 31, 31);">理论 (Eq. 18)：</span>

    $$
    P(Z \ge 0) \le \frac{1}{2} + \sqrt{\frac{1}{4} - \frac{1}{3 + M_4/M_2^2}}
    $$

*   **<span style="color: rgb(31, 31, 31);">代码实现</span>**<span style="color: rgb(31, 31, 31);">：</span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    # estimator.py
    elif is_M1_zero and ratio_42 < threshold_c1:
        term_denom = 3 + ratio_42
        inside_sqrt = 0.25 - 1.0 / term_denom
        delay_prob = 0.5 + np.sqrt(inside_sqrt)
    ```

#### **<span style="color: rgb(31, 31, 31);">Condition 3: 峰度超高 (Dominant Kurtosis)</span>**

*   <span style="color: rgb(31, 31, 31);">理论 (Eq. 19)：当 $\frac{M_4}{M_2^2} \ge \frac{M_2}{M_1^2}$ 时。这是一个简单的二阶矩约束形式。</span>

    $$
    P(Z \ge 0) \le 1 - \frac{M_1^2}{M_2} \quad (\text{if } M_1 < 0)
    $$

*   **<span style="color: rgb(31, 31, 31);">代码实现</span>**<span style="color: rgb(31, 31, 31);">：</span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    # estimator.py
    elif not is_M1_zero and ratio_42 >= ratio_21:
        if MZ1 < 0: # 均值小于预算，大部分概率在左边
            delay_prob = 1.0 - (MZ1**2) / (MZ2 + epsilon)
        else: # 均值大于预算，肯定大概率延误，上界直接设为 1
            delay_prob = 1.0
    ```

    > **<span style="color: rgb(31, 31, 31);">解读</span>**<span style="color: rgb(31, 31, 31);">：这其实就是 </span>**<span style="color: rgb(31, 31, 31);">Cantelli 不等式</span>**<span style="color: rgb(31, 31, 31);">（单边切比雪夫不等式）的形式。当四阶矩很大时，FMA 退化为二阶矩估计。</span>

#### **<span style="color: rgb(31, 31, 31);">Condition 4: 最复杂的情况 (Optimization Case)</span>**

*   <span style="color: rgb(31, 31, 31);">理论 (Eq. 20)：需要计算一个函数的上确界 (supremum)。</span>

    $$
    P \le 1 - \frac{4}{9}(2\sqrt{3}-3) \sup_{v>0} f(v)
    $$

    <span style="color: rgb(31, 31, 31);">其中 $f(v)$ 是关于 $v$ 的四次分式。论文指出，最优的 $v$ 是方程 $-M_1 v^3 + 3M_2 v^2 - 2M_4 = 0$ 的根。</span>

*   <span style="color: rgb(31, 31, 31);">代码实现 (Hardcore Mode)：</span><span style="color: rgb(31, 31, 31);">这部分代码并没有偷懒用近似，而是硬解了三次方程：</span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    # estimator.py
    # 1. 构造三次方程系数 [-M1, 3*M2, 0, -2*M4]
    coeff = [-MZ1, 3 * MZ2, 0, -2 * MZ4]
    # 2. 求根
    roots = np.roots(coeff)
    # 3. 筛选正实根
    roots = roots[np.isreal(roots)].real
    roots = roots[roots > epsilon]
    if roots.size > 0:
    # 4. 代入 f(v) 计算最大值
    vals = -2.0 * MZ1 / roots + 3.0 * MZ2 / (roots**2) - MZ4 / (roots**4)
    sup = float(np.max(vals))
    # 5. 算出概率上界
    delay_prob = 1.0 - (4.0 / 9.0) * (2.0 * sqrt3 - 3.0) * sup
    ```

    > **<span style="color: rgb(31, 31, 31);">解读</span>**<span style="color: rgb(31, 31, 31);">：这是代码中最“数学”的地方。通过求导找驻点，精确算出了论文要求的 <span class="math">$\sup f(v)$</span>，保证了 bound 的</span>**<span style="color: rgb(31, 31, 31);">紧致性 (Tightness)</span>**<span style="color: rgb(31, 31, 31);">。</span>

#### **<span style="color: rgb(31, 31, 31);">Condition 5: 通用情况 (General Case)</span>**

*   <span style="color: rgb(31, 31, 31);">理论 (Eq. 21)：</span><span style="color: rgb(31, 31, 31);"><span class="math">$P \le \frac{1}{2} + \frac{1}{2} \frac{a + 2M_1}{\sqrt{4M_2 + a^2 + 4M_1 a}}$</span></span>

*   **<span style="color: rgb(31, 31, 31);">代码实现</span>**<span style="color: rgb(31, 31, 31);">：</span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    # estimator.py
    else:
    term_num = a_param + 2 * MZ1
    term_denom_sq = 4 * MZ2 + a_param**2 + 4 * MZ1 * a_param
    delay_prob = 0.5 + 0.5 * term_num / np.sqrt(term_denom_sq)
    ```

### <span style="color: rgb(31, 31, 31);">3. 总结</span>

**<span style="color: rgb(31, 31, 31);">FMA 概率估算模块</span>**<span style="color: rgb(31, 31, 31);">是整个算法中最严谨的数学部分。</span>

1.  **<span style="color: rgb(31, 31, 31);">输入</span>**<span style="color: rgb(31, 31, 31);">：Z 变量的四个矩（描述了延误分布的形状）。</span>

2.  **<span style="color: rgb(31, 31, 31);">处理</span>**<span style="color: rgb(31, 31, 31);">：通过一套像“决策树”一样的 5 分支逻辑，自动选择最适合当前分布形状的不等式。</span>

3.  **<span style="color: rgb(31, 31, 31);">输出</span>**<span style="color: rgb(31, 31, 31);">：一个</span>**<span style="color: rgb(31, 31, 31);">最紧致的</span>**<span style="color: rgb(31, 31, 31);">延误概率上界。</span>

**<span style="color: rgb(31, 31, 31);">为什么它比普通方法好？</span>**

*   **<span style="color: rgb(31, 31, 31);">比切比雪夫 (Chebyshev) 强</span>**<span style="color: rgb(31, 31, 31);">：切比雪夫只用了二阶矩（Condition 3），而 FMA 在 Condition 4/5 中利用四阶矩进一步压缩了上界，使得估计结果不那么“保守”。</span>

*   **<span style="color: rgb(31, 31, 31);">比正态分布假设强</span>**<span style="color: rgb(31, 31, 31);">：它不假设分布是正态的，而是通过矩来适应任何奇形怪状的分布（比如双峰、长尾），这在交通路况中非常真实。</span>

***

## Z转换 (Z-Conversion)

**<span style="color: rgb(31, 31, 31);">Z-转换 (Z-Conversion)</span>**<span style="color: rgb(31, 31, 31);"> 模块是 FMA 算法中连接“EBE 计算结果”与“概率上界估算”的关键桥梁。</span>

<span style="color: rgb(31, 31, 31);">它的核心作用非常直观：</span>**<span style="color: rgb(31, 31, 31);">它通过坐标平移，将“是否准时”的问题转化为“延误量是否大于 0”的问题，从而让 FMA 不等式能够直接套用。</span>**

### <span style="color: rgb(31, 31, 31);">1. 为什么要引入 Z 变量？（设计动机）</span>

*   **<span style="color: rgb(31, 31, 31);">输入</span>**<span style="color: rgb(31, 31, 31);">：EBE 模块算出的是路径总时间 $G$ 的四个原点矩（$M_1, M_2, M_3, M_4$）。这些矩描述的是 $G$ 在数轴上的绝对分布位置。</span>

*   **<span style="color: rgb(31, 31, 31);">目标</span>**<span style="color: rgb(31, 31, 31);">：我们要算的是延误概率 </span> $P(G \ge T)$ 。

*   <span style="color: rgb(31, 31, 31);">[cite_start]</span>**<span style="color: rgb(31, 31, 31);">FMA 不等式的限制</span>**<span style="color: rgb(31, 31, 31);">：FMA 的标准理论（论文公式 1）给出的上界公式是针对 $P(X \ge 0)$ 的形式 。</span>

破局思路：

我们需要把目标分布“平移”一下，让临界点 \$T\$ 变成原点 \$0\$。

定义新随机变量 \$Z\$：

$$
Z = G^{\pi}(o) - T
$$

*   **<span style="color: rgb(31, 31, 31);">$G^{\pi}(o)$</span>**<span style="color: rgb(31, 31, 31);">：从起点出发的随机行程时间。</span>

*   **<span style="color: rgb(31, 31, 31);">$T$</span>**<span style="color: rgb(31, 31, 31);">：固定的时间预算（常数）。</span>

这样一来，问题就转换了：

$$
P(\text{延误}) = P(G \ge T) \Longleftrightarrow P(G - T \ge 0) \Longleftrightarrow P(Z \ge 0)
$$

<span style="color: rgb(31, 31, 31);">一旦我们求出了 $Z$ 的四个矩，就可以直接把它们丢进 FMA 的标准公式里算出概率上界。</span>

### <span style="color: rgb(31, 31, 31);">2. 数学推导：如何计算 Z 的矩？</span>

<span style="color: rgb(31, 31, 31);">这里用到了数学期望的线性性质和</span>**<span style="color: rgb(31, 31, 31);">二项式定理</span>**<span style="color: rgb(31, 31, 31);"> $(a-b)^k$ 的展开。因为 $T$ 是常数，所以 $E[T] = T, E[T^2] = T^2$。</span>

**<span style="color: rgb(31, 31, 31);">论文对应</span>**<span style="color: rgb(31, 31, 31);">：Section IV-B, 公式 (8) - (11) 。</span>

#### **<span style="color: rgb(31, 31, 31);">一阶矩 $M_1(Z)$ (期望延误量)</span>**

<span style="color: rgb(31, 31, 31);">$$M_1(Z) = E[G - T] = E[G] - T = M_1^{\pi}(o) - T$$</span>

> **<span style="color: rgb(31, 31, 31);">含义</span>**<span style="color: rgb(31, 31, 31);">：如果 $M_1(Z) > 0$，说明平均来看你已经迟到了；如果 $&#x3C;0$，说明平均还有缓冲时间。</span>

#### **<span style="color: rgb(31, 31, 31);">二阶矩 $M_2(Z)$</span>**

展开 \$(G - T)^2 = G^2 - 2GT + T^2\$：

<span style="color: rgb(31, 31, 31);">$$M_2(Z) = E[G^2 - 2GT + T^2] = E[G^2] - 2T \cdot E[G] + T^2$$</span>

<span style="color: rgb(31, 31, 31);">$$= M_2^{\pi}(o) - 2 T M_1^{\pi}(o) + T^2$$</span>

> **<span style="color: rgb(31, 31, 31);">注意</span>**<span style="color: rgb(31, 31, 31);">：这里不是简单的方差，而是 $Z$ 关于原点的二阶矩。</span>

#### **<span style="color: rgb(31, 31, 31);">三阶矩 $M_3(Z)$</span>**

展开 \$(G - T)^3 = G^3 - 3G^2T + 3GT^2 - T^3\$：

<span style="color: rgb(31, 31, 31);">$$M_3(Z) = M_3^{\pi}(o) - 3T M_2^{\pi}(o) + 3T^2 M_1^{\pi}(o) - T^3$$</span>

#### **<span style="color: rgb(31, 31, 31);">四阶矩 $M_4(Z)$</span>**

展开 \$(G - T)^4\$（系数是 1, 4, 6, 4, 1）：

<span style="color: rgb(31, 31, 31);">$$M_4(Z) = M_4^{\pi}(o) - 4T M_3^{\pi}(o) + 6T^2 M_2^{\pi}(o) - 4T^3 M_1^{\pi}(o) + T^4$$</span>

***

### <span style="color: rgb(31, 31, 31);">3. 代码实现对照</span>

<span style="color: rgb(31, 31, 31);">在 </span>`estimator.py` 中，这一过程被极其精准地复现了。你可以看到代码中的变量 `MZ` 对应 <span style="color: rgb(31, 31, 31);">$M(Z)$</span>，`M` 对应 <span style="color: rgb(31, 31, 31);">$M^{\pi}(o)$</span>。

```
# --- 1. Z-转换 (The Z-Conversion Module) ---
# 我们关心的是延误量 Z = G - T 是否 >= 0
# 根据公式 (8) - (11) 计算 Z 的矩

# Eq. (8): 线性平移
MZ1 = M1 - T

# Eq. (9): (G-T)^2 展开
# 对应论文: M2(Z) = M2 - 2*T*M1 + T^2
MZ2 = M2 - 2*T*M1 + T**2

# Eq. (10): (G-T)^3 展开
# 系数对应: 1, -3, +3, -1
MZ3 = M3 - 3*T*M2 + 3*(T**2)*M1 - T**3

# Eq. (11): (G-T)^4 展开
# 系数对应: 1, -4, +6, -4, +1 (杨辉三角第四行)
# 这一步计算量最大，包含了所有低阶矩的信息
MZ4 = M4 - 4*T*M3 + 6*(T**2)*M2 - 4*(T**3)*M1 + T**4
```

### <span style="color: rgb(31, 31, 31);">4. 深度理解：Z 的性质</span>

1.  <span style="color: rgb(31, 31, 31);">形状不变性：</span><span style="color: rgb(31, 31, 31);">Z-转换只是把分布图在横轴上左右平移了。</span>

    *   <span style="color: rgb(31, 31, 31);"><span class="math">$Z$</span> 的</span>**<span style="color: rgb(31, 31, 31);">方差</span>**<span style="color: rgb(31, 31, 31);"> (Variance)、</span>**<span style="color: rgb(31, 31, 31);">偏度</span>**<span style="color: rgb(31, 31, 31);"> (Skewness)、</span>**<span style="color: rgb(31, 31, 31);">峰度</span>**<span style="color: rgb(31, 31, 31);"> (Kurtosis) 与原始的 <span class="math">$G$</span> 是完全一样的。</span>

    *   <span style="color: rgb(31, 31, 31);">例如：<span class="math">$Var(Z) = M_2(Z) - (M_1(Z))^2$</span>，如果你把上面的公式代进去化简，你会发现它恒等于 <span class="math">$M_2 - M_1^2 = Var(G)$</span>。</span>

2.  **<span style="color: rgb(31, 31, 31);">符号的物理意义</span>**<span style="color: rgb(31, 31, 31);">：</span>

    *   <span style="color: rgb(31, 31, 31);">EBE 算出的 <span class="math">$M_1, M_2 \dots$</span> 都是正数（因为时间恒为正）。</span>

    *   <span style="color: rgb(31, 31, 31);">Z-转换后的 <span class="math">$MZ1, MZ3$</span> </span>**<span style="color: rgb(31, 31, 31);">可能是负数</span>**<span style="color: rgb(31, 31, 31);">（代表分布重心在预算左侧）。</span>

    *   <span style="color: rgb(31, 31, 31);">正是这种正负号的变化，决定了后续 FMA 会进入哪个 </span>**<span style="color: rgb(31, 31, 31);">Condition</span>**<span style="color: rgb(31, 31, 31);">（例如 Condition 3 专门判断 <span class="math">$MZ1 &#x26;lt; 0$</span> 的情况，此时大概率准时，延误概率极低）。</span>

### <span style="color: rgb(31, 31, 31);">总结</span>

Z-转换 (Z-Conversion) 是一个看似简单（仅仅是代数展开）但至关重要的步骤。

它把一个“带约束的路径规划问题”（$G \le T$）标准化为了一个“零点概率估计问题”（$Z \ge 0$），使得我们可以复用通用的 FMA 概率不等式来评估风险。

***

## <span style="color: rgb(31, 31, 31);">广义策略迭代 (GPI)</span>

**<span style="color: rgb(31, 31, 31);">广义策略迭代 (Generalized Policy Iteration, GPI)</span>**<span style="color: rgb(31, 31, 31);"> 是 FMA 算法的“大脑”和“执行官”。</span>

<span style="color: rgb(31, 31, 31);">在前面的步骤中，我们已经拥有了计算器（EBE，算矩）和裁判（FMA，算概率）。GPI 的任务就是利用这两个工具，指挥策略不断进化，从一个普通的“平均最快”路线，进化成一条“风险最小”的 SOTA 路线。</span>

<span style="color: rgb(31, 31, 31);">它的核心逻辑是：</span>**<span style="color: rgb(31, 31, 31);">“初始化 -> 变异 -> 评估 -> 优胜劣汰”</span>**<span style="color: rgb(31, 31, 31);"> 的循环。</span>

### <span style="color: rgb(31, 31, 31);">第一步：初始化 (Initialization)</span>

理论核心：

一切迭代都需要一个起点。论文指出，最合理的起点是 LET (Least Expected Time) 策略，即“平均时间最短”的路径。虽然它不一定稳（可能方差大），但它通常离最优解不远。

*   **<span style="color: rgb(31, 31, 31);">论文对应</span>**<span style="color: rgb(31, 31, 31);">：Section IV-D, "initialize the deterministic policy $\pi_0$ as the LET path" 。</span>

*   **<span style="color: rgb(31, 31, 31);">算法对应</span>**<span style="color: rgb(31, 31, 31);">：Algorithm 2, Init 行。</span>

**<span style="color: rgb(31, 31, 31);">代码实现 (</span>**`GPI.py`)：

```
def initialize_policy_let(G, destination): 
"""用 LET（Least Expected Time）初始化策略。""" 
# 使用 m1 (平均时间) 作为权重，调用 Dijkstra 算法 
try: # nx.shortest_path 返回的是 [node1, node2, ..., destination] 
nx.shortest_path(G, target=destination, weight="m1") 
```

> **<span style="color: rgb(31, 31, 31);">原理说明</span>**<span style="color: rgb(31, 31, 31);">：代码直接调用 </span>`networkx.shortest_path` 并指定 `weight="m1"`，这就是标准的 Dijkstra 算法求最短路。这为后续的迭代提供了一个扎实的基础策略 <span style="color: rgb(31, 31, 31);"><span class="math">$\pi_0$</span></span>。

***

### <span style="color: rgb(31, 31, 31);">第二步：策略变异 (Policy Variation) —— 试错机制</span>

理论核心：

为了找到更好的路，我们需要打破现状。论文定义了一个 “策略变异” (Policy Variation) 操作，记为 Eq. (22)：

<span style="color: rgb(31, 31, 31);"><span class="math">$\pi'(s) = \begin{cases} l &#x26;amp; \text{if } s = i \\ \pi(s) &#x26;amp; \text{if } s \neq i \end{cases}$</span></span>

<span style="color: rgb(31, 31, 31);">其中 <span class="math">$i$</span> 是某个节点，<span class="math">$l$</span> 是 <span class="math">$i$</span> 的一个新邻居（<span class="math">$l \neq \pi(i)$</span>）。简单说就是：</span>**<span style="color: rgb(31, 31, 31);">“走到路口 <span class="math">$i$</span> 时，我这次不走原来的路了，换个方向试试。”</span>**

*   **<span style="color: rgb(31, 31, 31);">论文对应</span>**<span style="color: rgb(31, 31, 31);">：Section IV-D, Eq. (22) [cite_start]。</span>

**<span style="color: rgb(31, 31, 31);">代码实现 (</span>**`GPI.py` -> `fma_solver_paper_like`)：

<span style="color: rgb(31, 31, 31);">代码使用了一种 </span>**<span style="color: rgb(31, 31, 31);">随机贪心 (Stochastic Greedy)</span>**<span style="color: rgb(31, 31, 31);"> 的方式来实现变异</span>

> **<span style="color: rgb(31, 31, 31);">原理说明</span>**<span style="color: rgb(31, 31, 31);">：</span>
>
> *   **<span style="color: rgb(31, 31, 31);">为什么随机？</span>**<span style="color: rgb(31, 31, 31);"> 搜索空间太大了（所有节点的所有邻居组合）。代码采用</span>**<span style="color: rgb(31, 31, 31);">蒙特卡洛 (Monte Carlo)</span>**<span style="color: rgb(31, 31, 31);"> 风格的优化：随机在当前路径上找一个点“突变”。</span>
>
> *   **<span style="color: rgb(31, 31, 31);">合理性</span>**<span style="color: rgb(31, 31, 31);">：只要迭代次数 <span class="math">$K$</span> 足够大，这种随机尝试大概率能覆盖到那些能显著降低风险的“捷径”。</span>

***

### <span style="color: rgb(31, 31, 31);">第三步：评估与更新 (Evaluation &#x26; Improvement) —— 优胜劣汰</span>

理论核心：

有了新策略 $\pi'$，我们需要判断它好不好。

1.  **<span style="color: rgb(31, 31, 31);">评估</span>**<span style="color: rgb(31, 31, 31);">：调用 Algorithm 1（即 EBE + FMA）算出新策略的延误概率上界 <span class="math">$g^{\pi'}(o, T)$</span>。</span>

2.  **<span style="color: rgb(31, 31, 31);">比较</span>**<span style="color: rgb(31, 31, 31);">：如果 <span class="math">$g^{\pi'} &#x26;lt; g^{\pi}$</span>，说明新路更稳，于是更新策略 <span class="math">$\pi \leftarrow \pi'$</span>。</span>

*   <span style="color: rgb(31, 31, 31);">[cite_start]</span>**<span style="color: rgb(31, 31, 31);">论文对应</span>**<span style="color: rgb(31, 31, 31);">：Algorithm 2, Line 6-9 。</span>

**<span style="color: rgb(31, 31, 31);">代码实现 (</span>**`GPI.py`)

这里 \_policy\_metrics 内部封装了整个评估流程：

evaluate\_policy\_moments (EBE) $\rightarrow$ path\_moments $\rightarrow$ calculate\_sota\_probability (FMA) $\rightarrow$ delay\_bound。

> **<span style="color: rgb(31, 31, 31);">原理说明</span>**<span style="color: rgb(31, 31, 31);">：这是典型的 </span>**<span style="color: rgb(31, 31, 31);">贪心策略 (Greedy Approach)</span>**<span style="color: rgb(31, 31, 31);">。虽然每次只改一步，但每一步都确保了概率上界在下降（或者不变）。由于概率有下界（0），这种单调下降的过程最终会收敛。</span>

### <span style="color: rgb(31, 31, 31);">总结：GPI 的工作流</span>

1.  **<span style="color: rgb(31, 31, 31);">开局 (Start)</span>**<span style="color: rgb(31, 31, 31);">：拿一张地图，先按“平均时间”画一条线（LET 路径）。</span>

2.  **<span style="color: rgb(31, 31, 31);">循环 (Loop)</span>**<span style="color: rgb(31, 31, 31);">：</span>

    *   **<span style="color: rgb(31, 31, 31);">突变</span>**<span style="color: rgb(31, 31, 31);">：在这条线上随便找个路口，强行换个方向走。</span>

    *   **<span style="color: rgb(31, 31, 31);">算命</span>**<span style="color: rgb(31, 31, 31);">：用 FMA 算法算一算，换方向后，迟到的风险是变大了还是变小了？</span>

    *   **<span style="color: rgb(31, 31, 31);">抉择</span>**<span style="color: rgb(31, 31, 31);">：</span>

        *   <span style="color: rgb(31, 31, 31);">风险变小了 <span class="math">$\rightarrow$</span> “好，以后就走这条新路！”（更新策略）。</span>
        *   <span style="color: rgb(31, 31, 31);">风险变大了 <span class="math">$\rightarrow$</span> “算了，还是按原路走”（丢弃变异）。</span>

3.  **<span style="color: rgb(31, 31, 31);">收敛 (End)</span>**<span style="color: rgb(31, 31, 31);">：试了 <span class="math">$K$</span> 次都没发现更好的路，或者所有路口都试过了，输出最终路线。</span>

<span style="color: rgb(31, 31, 31);">这就是 </span>**<span style="color: rgb(31, 31, 31);">GPI</span>**<span style="color: rgb(31, 31, 31);">：一个通过</span>**<span style="color: rgb(31, 31, 31);">不断试错</span>**<span style="color: rgb(31, 31, 31);">和</span>**<span style="color: rgb(31, 31, 31);">精确风险评估</span>**<span style="color: rgb(31, 31, 31);">来寻找最稳路线的进化过程。</span>

***

## <span style="color: rgb(31, 31, 31);">数据处理对照</span>

**<span style="color: rgb(31, 31, 31);">数据处理 (Data Processing)</span>**<span style="color: rgb(31, 31, 31);"> 模块是整个 FMA 算法实现的基石。它的主要任务是将原始的交通路网数据（CSV 格式）转化为算法所需的、包含 </span>**<span style="color: rgb(31, 31, 31);">1~4 阶原点矩 ($M_1, M_2, M_3, M_4$)</span>**<span style="color: rgb(31, 31, 31);"> 的图结构数据。</span>

<span style="color: rgb(31, 31, 31);">由于原始数据通常只提供“平均通行时间”（即一阶矩 $M_1$），该模块必须基于统计学假设（如正态分布）来</span>**<span style="color: rgb(31, 31, 31);">生成</span>**<span style="color: rgb(31, 31, 31);">缺失的高阶矩数据。</span>

<span style="color: rgb(31, 31, 31);">以下是基于代码 </span>`calculator.py` 和 `main.py` 以及论文实验部分的详细原理解析。

***

### <span style="color: rgb(31, 31, 31);">1. 数据输入与清洗</span>

*   **<span style="color: rgb(31, 31, 31);">输入源</span>**<span style="color: rgb(31, 31, 31);">：CSV 文件（如 </span>`SiouxFalls_network.csv`）。

*   **<span style="color: rgb(31, 31, 31);">关键列</span>**<span style="color: rgb(31, 31, 31);">：</span>

    *   `From`, `To`: 定义路段的起点和终点（拓扑结构）。
    *   `Cost`: 路段的平均通行时间。
    *   `Volume`: 车流量（**<span style="color: rgb(31, 31, 31);">注意：在 FMA 复现中，此列被忽略，未参与计算</span>**）。

**<span style="color: rgb(31, 31, 31);">代码对应 (</span>**`calculator.py`)：

<span style="color: rgb(68, 71, 70);">Python</span>

```
df = pd.read_csv(csv_path, usecols=["From", "To", "Cost"])
df["M1"] = df["Cost"].astype(float)  # 直接将 Cost 作为一阶矩 M1
```

***

### <span style="color: rgb(31, 31, 31);">2. 核心：矩的生成 (Moment Generation)</span>

<span style="color: rgb(31, 31, 31);">这是数据处理中最关键的一步。我们需要从仅有的 $M_1$ 推导出 $M_2, M_3, M_4$。</span>

#### **<span style="color: rgb(31, 31, 31);">A. 标准差 $\sigma$ 与方差生成</span>**

<span style="color: rgb(31, 31, 31);">论文在实验部分提到，路段的标准差 $\sigma$ 是基于均值生成的。代码提供了两种生成模式：</span>

1.  <span style="color: rgb(31, 31, 31);">随机模式 (Stochastic)（论文描述）：</span><span style="color: rgb(31, 31, 31);">[cite_start]论文提到 $\sigma_{ij} \sim \text{Uniform}(0, \kappa) M_1^{ij}$ 。这意味着标准差是均值的一定比例，且带有随机性。</span>

2.  <span style="color: rgb(31, 31, 31);">确定性模式 (Deterministic)（代码默认）：</span><span style="color: rgb(31, 31, 31);">为了复现时的结果可对齐，代码中常使用固定比例 $\sigma = \kappa \cdot M_1$。</span>

**<span style="color: rgb(31, 31, 31);">代码逻辑 (</span>**`calculator.py`):

<span style="color: rgb(68, 71, 70);">Python</span>

```
# 如果启用了随机化 (randomize_variance=True)
sigma = df["M1"] * float(kappa) * np.random.rand(df.shape[0])
# 如果未启用随机化 (randomize_variance=False) -> 复现脚本通常用这个
sigma = df["M1"] * float(kappa)
# 计算方差
variance = sigma**2
```

*   **<span style="color: rgb(31, 31, 31);"><span class="math">$\kappa$</span> (Kappa)</span>**<span style="color: rgb(31, 31, 31);">: 变异系数参数（如 0.3），控制路段的波动程度。</span>

#### **<span style="color: rgb(31, 31, 31);">B. 高阶矩推导 (基于高斯假设)</span>**

<span style="color: rgb(31, 31, 31);">一旦有了均值 <span class="math">$\mu$</span> (<span class="math">$M_1$</span>) 和方差 <span class="math">$\sigma^2$</span> (</span>`variance`)，代码假设通行时间服从**<span style="color: rgb(31, 31, 31);">正态分布 (Gaussian Distribution)</span>** 来推导原点矩。这是因为正态分布的高阶矩可以完全由均值和方差确定。

*   <span style="color: rgb(31, 31, 31);">二阶原点矩 <span class="math">$M_2 = E[X^2]$</span>:</span><span style="color: rgb(31, 31, 31);"><span class="math">$M_2 = \mu^2 + \sigma^2$</span></span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    df["M2"] = df["M1"] ** 2 + df["variance"]
    ```

*   <span style="color: rgb(31, 31, 31);">三阶原点矩 <span class="math">$M_3 = E[X^3]$</span>:</span><span style="color: rgb(31, 31, 31);">正态分布性质：<span class="math">$E[X^3] = \mu^3 + 3\mu\sigma^2$</span></span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    df["M3"] = df["M1"] ** 3 + 3 * df["M1"] * df["variance"]
    ```

*   <span style="color: rgb(31, 31, 31);">四阶原点矩 <span class="math">$M_4 = E[X^4]$</span>:</span><span style="color: rgb(31, 31, 31);">正态分布性质：<span class="math">$E[X^4] = \mu^4 + 6\mu^2\sigma^2 + 3\sigma^4$</span></span><span style="color: rgb(68, 71, 70);">Python</span>

    ```
    df["M4"] = (
    df["M1"] ** 4
    + 6 * (df["M1"] ** 2) * df["variance"]
    + 3 * (df["variance"] ** 2)
    )
    ```

> **<span style="color: rgb(31, 31, 31);">原理说明</span>**<span style="color: rgb(31, 31, 31);">：之所以要费劲算 <span class="math">$M_3$</span> 和 <span class="math">$M_4$</span>，是因为 FMA 算法在后续的概率估算（Condition 4 等）中，需要利用偏度（由 <span class="math">$M_3$</span> 决定）和峰度（由 <span class="math">$M_4$</span> 决定）来捕捉长尾风险。虽然这里是用正态分布生成的，但 FMA 算法本身并不知道分布是正态的，它只会看到这四个数值。</span>

***

### <span style="color: rgb(31, 31, 31);">3. 图结构构建 (Graph Construction)</span>

<span style="color: rgb(31, 31, 31);">处理完 DataFrame 后，需要将其转换为算法可遍历的图结构。</span>

**<span style="color: rgb(31, 31, 31);">代码对应 (</span>**`calculator.py` -> `df_to_graph`)：

*   <span style="color: rgb(31, 31, 31);">使用 </span>`networkx.DiGraph`（有向图）。

*   <span style="color: rgb(31, 31, 31);">将计算好的四个矩作为</span>**<span style="color: rgb(31, 31, 31);">边属性 (Edge Attributes)</span>**<span style="color: rgb(31, 31, 31);"> 存储。</span>

<span style="color: rgb(68, 71, 70);">Python</span>

```
G.add_edge(
row["From"],
row["To"],
# 存入核心数据，供 EBE 模块调用
m1=float(row["M1"]),
m2=float(row["M2"]),
m3=float(row["M3"]),
m4=float(row["M4"]),
# 辅助数据
variance=float(row.get("variance", 0.0)),
)
```

***

### <span style="color: rgb(31, 31, 31);">4. 总结：数据流全景图</span>

<span style="color: rgb(31, 31, 31);">整个数据处理流程可以概括为：</span>

1.  <span style="color: rgb(31, 31, 31);">Raw Data: CSV (只包含拓扑 From/To 和 均值 Cost)</span><span style="color: rgb(31, 31, 31);"><span class="math">$\downarrow$</span></span>

2.  <span style="color: rgb(31, 31, 31);">Assumption: 引入参数 kappa=0.3 和 正态分布假设。</span><span style="color: rgb(31, 31, 31);"><span class="math">$\downarrow$</span></span>

3.  **<span style="color: rgb(31, 31, 31);">Moment Calculation</span>**<span style="color: rgb(31, 31, 31);">:</span>

    *   <span style="color: rgb(31, 31, 31);"><span class="math">$M_1 \leftarrow Cost$</span></span>

    *   <span style="color: rgb(31, 31, 31);"><span class="math">$\sigma \leftarrow Cost \times \kappa$</span></span>

    *   <span style="color: rgb(31, 31, 31);"><span class="math">$M_2, M_3, M_4 \leftarrow f(M_1, \sigma)$</span> (利用代数公式)</span><span style="color: rgb(31, 31, 31);"><span class="math">$\downarrow$</span></span>

4.  <span style="color: rgb(31, 31, 31);">Graph Object: NetworkX DiGraph (每条边携带完整 <span class="math">$m_1 \dots m_4$</span> 属性)</span><span style="color: rgb(31, 31, 31);"><span class="math">$\downarrow$</span></span>

5.  **<span style="color: rgb(31, 31, 31);">Ready</span>**<span style="color: rgb(31, 31, 31);">: 供给 </span>`GPI` 和 `Calculator` 模块进行路径规划。

<span style="color: rgb(31, 31, 31);">这个模块虽然代码量不大，但它确立了实验的物理环境。如果在这里使用了不同的分布假设（例如对数正态分布，如论文附录提到的），<span class="math">$M_3, M_4$</span> 的计算公式就会改变，进而影响最终选出的 SOTA 路径。</span>
