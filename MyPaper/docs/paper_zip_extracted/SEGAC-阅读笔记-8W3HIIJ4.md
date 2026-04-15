# SEGAC 阅读笔记

## 异策略广义策略梯度**<span style="color: rgb(31, 31, 31);"> (Off-Policy Generalized Policy Grad)</span>**

<span style="color: rgb(31, 31, 31);">这其实是两个数学技巧的组合拳：</span>

1.  **<span style="color: rgb(31, 31, 31);">广义 (Generalized)：</span>**<span style="color: rgb(31, 31, 31);"> 处理“概率”这个特殊目标。</span>

2.  **<span style="color: rgb(31, 31, 31);">异策略 (Off-Policy)：</span>**<span style="color: rgb(31, 31, 31);"> 处理“数据来源不同”的问题。</span>

### <span style="color: rgb(31, 31, 31);">第一阶段：设定目标</span>

首先，我们要优化的目标是“准时到达的概率”。

$$
J(\theta)
$$

在数学上，这可以写成所有“能准时到达的路径（轨迹 \$\tau\$）”发生的概率之和（积分）：

$$
J(\theta) = \int (\text{是否准时?}) \times (\text{轨迹 } \tau \text{ 发生的概率 } \pi_{\theta}(\tau)) \, d\tau
$$

*   **<span style="color: rgb(31, 31, 31);">是否准时?</span>**<span style="color: rgb(31, 31, 31);"> ：这是一个指示函数，准时就是 1，不准时就是 0。</span>

*   **<span style="color: rgb(31, 31, 31);">$\pi_{\theta}(\tau)$</span>**<span style="color: rgb(31, 31, 31);"> ：是</span>**<span style="color: rgb(31, 31, 31);">新司机</span>**<span style="color: rgb(31, 31, 31);">（当前策略）跑出这条路径的概率。</span>

<span style="color: rgb(31, 31, 31);">我们需要求它的</span>**<span style="color: rgb(31, 31, 31);">梯度</span>**<span style="color: rgb(31, 31, 31);"> $\nabla J(\theta)$，以便更新参数让这个概率变大。</span>

### <span style="color: rgb(31, 31, 31);">第二阶段：梯度的“大挪移”</span>

<span style="color: rgb(31, 31, 31);">我们要对上面那个公式求导。根据积分求导法则，梯度符号 $\nabla$ 可以钻进积分号里面去 ：</span>

$$
\nabla J(\theta) = \int (\text{是否准时?}) \times \nabla \pi_{\theta}(\tau) \, d\tau
$$

卡点出现了：

要在计算机里算这个积分，我们通常需要把它变成一个\*\*期望（Expectation, \$\mathbb{E}\$）\*\*的形式，这样就可以通过“采样”（跑几次车取平均值）来估算。

但是，现在的公式里只有 \$\nabla \pi\$，没有单纯的 \$\pi\$ 或 \$\mu\$，这不符合期望的定义（期望必须长得像 \$\int \dots p(x) dx\$）。

### <span style="color: rgb(31, 31, 31);">第三阶段：魔法变换（核心推导）</span>

<span style="color: rgb(31, 31, 31);">为了凑出我们想要的“期望”形式，我们需要引入两个“帮手”：</span>

1.

    $$
    \pi_{\theta}(\tau)
    $$

    <span style="color: rgb(31, 31, 31);">为了利用“对数导数技巧”（Log-Derivative Trick）。</span>

2.

    $$
    \mu_{\theta}(\tau)
    $$

    <span style="color: rgb(31, 31, 31);">这是</span>**<span style="color: rgb(31, 31, 31);">老司机</span>**<span style="color: rgb(31, 31, 31);">（行为策略）的概率，因为数据是他跑出来的，我们需要凑出关于他的分布。</span>

<span style="color: rgb(31, 31, 31);">我们在积分内部</span>**<span style="color: rgb(31, 31, 31);">同时乘上和除以</span>**<span style="color: rgb(31, 31, 31);">这两个数（相当于乘 1，数值不变）：</span>

$$
\nabla J(\theta) = \int (\text{是否准时?}) \times \underbrace{\frac{\nabla \pi_{\theta}(\tau)}{\pi_{\theta}(\tau)}}_{\text{变化 1}} \times \underbrace{\frac{\pi_{\theta}(\tau)}{\mu_{\theta}(\tau)}}_{\text{变化 2}} \times \mu_{\theta}(\tau) \, d\tau
$$

<span style="color: rgb(31, 31, 31);">这一步非常关键，我们来仔细看这两个变化 ：</span>

1.  **<span style="color: rgb(31, 31, 31);">变化 1 </span>** $(\frac{\nabla \pi}{\pi})$ ：<span style="color: rgb(31, 31, 31);">(\ln x)' = \frac{x'}{x}，这一项可以直接变成 $\nabla \log \pi_{\theta}(\tau)$。这就是强化学习中经典的“对数梯度”。</span>

2.  **<span style="color: rgb(31, 31, 31);">变化 2 ($\frac{\pi}{\mu}$)</span>**<span style="color: rgb(31, 31, 31);">：这正是我们之前提到的</span>**<span style="color: rgb(31, 31, 31);">重要性采样比率</span>**<span style="color: rgb(31, 31, 31);"> $\rho(\tau)$（修正系数）。</span>

3.  **<span style="color: rgb(31, 31, 31);">$\mu_{\theta}(\tau)$</span>**<span style="color: rgb(31, 31, 31);">：剩下的这一项，正好构成了“在老司机 $\mu$ 分布下的期望”。</span>

### <span style="color: rgb(31, 31, 31);">第四阶段：最终公式</span>

<span style="color: rgb(31, 31, 31);">经过上面的变换，积分符号 $\int \dots \mu_{\theta}(\tau) d\tau$ 就变成了期望符号 $\mathbb{E}_{\tau \sim \mu}$。</span>

<span style="color: rgb(31, 31, 31);">于是我们得到了</span>**<span style="color: rgb(31, 31, 31);">定理 2 (Off-Policy GPG)</span>**<span style="color: rgb(31, 31, 31);"> 的最终形态 ：</span>

$$
\nabla J(\theta) = \mathbb{E}_{\tau \sim \mu} \left[ (\text{是否准时?}) \times \nabla \log \pi_{\theta}(\tau) \times \rho(\tau) \right]
$$

<span style="color: rgb(31, 31, 31);">这个公式告诉计算机：</span>

1.  <span style="color: rgb(31, 31, 31);">拿老司机（$\mu$）的数据来算。</span>

2.  <span style="color: rgb(31, 31, 31);">看看这次有没有准时（是否准时）。</span>

3.  <span style="color: rgb(31, 31, 31);">算一下新司机想怎么调参数（$\nabla \log \pi$）。</span>

4.  **<span style="color: rgb(31, 31, 31);">关键点：</span>**<span style="color: rgb(31, 31, 31);"> 乘以一个</span>**<span style="color: rgb(31, 31, 31);">修正系数</span>**<span style="color: rgb(31, 31, 31);"> $\rho(\tau)$。</span>

***

## 修正系数 (WIS & CV)

### <span style="color: rgb(31, 31, 31);">1. 数学上的“死胡同”</span>

<span style="color: rgb(31, 31, 31);">回忆一下修正系数（重要性采样比率）的公式：</span>

$$
\rho = \frac{\text{新司机想做的概率 } \pi(a|s)}{\text{老司机实际做的概率 } \mu(a|s)}
$$

*   <span style="color: rgb(31, 31, 31);">如果老司机（$\mu$）在某个路口</span>**<span style="color: rgb(31, 31, 31);">从来不</span>**<span style="color: rgb(31, 31, 31);">右转，那么分母 $\mu(a|s) = 0$。</span>

*   <span style="color: rgb(31, 31, 31);">如果新司机（$\pi$）</span>**<span style="color: rgb(31, 31, 31);">想</span>**<span style="color: rgb(31, 31, 31);">尝试右转，分子 $\pi(a|s) > 0$。</span>

*   <span style="color: rgb(31, 31, 31);">结果就是：</span>**<span style="color: rgb(31, 31, 31);">除以零</span>**<span style="color: rgb(31, 31, 31);">。这在数学上是无意义的，计算机也没法算。</span>

### <span style="color: rgb(31, 31, 31);">2. 逻辑上的“无知”</span>

<span style="color: rgb(31, 31, 31);">抛开公式，从常识角度看其实更好理解：</span>

*   **<span style="color: rgb(31, 31, 31);">异策略的本质</span>**<span style="color: rgb(31, 31, 31);">是：“我看你这么做（数据），我也能学到结果。”</span>

*   <span style="color: rgb(31, 31, 31);">如果老司机</span>**<span style="color: rgb(31, 31, 31);">从来没有</span>**<span style="color: rgb(31, 31, 31);">右转过，我们就</span>**<span style="color: rgb(31, 31, 31);">没有任何关于右转的数据</span>**<span style="color: rgb(31, 31, 31);">（不知道右转后是堵车、掉悬崖还是捡金币）。</span>

*   <span style="color: rgb(31, 31, 31);">既然没有数据，我们就没法评估“右转”到底是好是坏。既然没法评估，新司机自然也就没法学习这个动作。</span>

<span style="color: rgb(31, 31, 31);">在强化学习的术语里，这被称为违反了 </span>**<span style="color: rgb(31, 31, 31);">“覆盖假设” (Coverage Assumption)</span>**<span style="color: rgb(31, 31, 31);"> —— 即老司机必须尝试过所有新司机可能想尝试的动作。</span>

### <span style="color: rgb(31, 31, 31);">3. 方差爆炸</span>

<span style="color: rgb(31, 31, 31);">在实际情况中，更常见的头疼问题是“分母特别小”。</span>

**<span style="color: rgb(31, 31, 31);">让我们来思考一个新场景：</span>**

<span style="color: rgb(31, 31, 31);">假设老司机</span>**<span style="color: rgb(31, 31, 31);">极少</span>**<span style="color: rgb(31, 31, 31);">右转（概率是 0.001），但他偶尔还是转了一次。而我们的新司机觉得右转是个好主意（概率是 0.5）。</span>

这时候修正系数 \$\rho\$ 算出来就是：

<span style="color: rgb(31, 31, 31);">$$\frac{0.5}{0.001} = 500$$</span>

<span style="color: rgb(31, 31, 31);">这意味这条数据的权重被放大了 </span>**<span style="color: rgb(31, 31, 31);">500 倍</span>**<span style="color: rgb(31, 31, 31);">！</span>

<span style="color: rgb(31, 31, 31);">这种</span>**<span style="color: rgb(31, 31, 31);">忽大忽小</span>**<span style="color: rgb(31, 31, 31);">的修正系数（有时是 1，有时突然变成 500），会使得</span>训练会变得非常不稳定（方差很大），因为模型会被这些巨大的数值突然带偏。

### 4. 解决方案

1.  **<span style="color: rgb(31, 31, 31);">加权重要性采样 (Weighted Importance Sampling, WIS):</span>**

    *   $$
        \tilde{\rho}(\tau_{\mu}^{(j)}) = \frac{\rho(\tau_{\mu}^{(j)})}{\sum_{j=1}^{M} \rho(\tau_{\mu}^{(j)})}
        $$

    *   $$
        \text{默契度} = \frac{\text{新司机想这么开的概率 } \pi(\tau)}{\text{老司机实际这么开的概率 } \mu(\tau)}
        $$

    *   <span style="color: rgb(31, 31, 31);">这是给 </span>**<span style="color: rgb(31, 31, 31);">Actor (策略网络)</span>**<span style="color: rgb(31, 31, 31);"> 用的。</span>

    *   <span style="color: rgb(31, 31, 31);">就像刚才说的，如果修正系数偶尔爆表（比如 500），WIS 会通过归一化（除以所有系数之和）把这个数值“拉”回来，让它不要太离谱。</span>

    *   它引入了**偏差（Bias）**。标准的比率是无偏估计，而加权后的比率是有偏的。但在强化学习实践中，为了换取训练的稳定性，这种偏差通常是可以接受的 。

2.  **<span style="color: rgb(31, 31, 31);">控制变量 (Control Variate, CV):</span>**

    *   $$
        y_{k}=\frac{\pi(a_{k}|s_{k})}{\mu(a_{k}|s_{k})}b_{\phi^{-}}^{\pi}(s_{k+1}) + \underbrace{(1-\frac{\pi(a_{k}|s_{k})}{\mu(a_{k}|s_{k})})b_{\phi}(s_{k})}_{\text{控制变量项}}
        $$

    *   <span style="color: rgb(31, 31, 31);">这是给 </span>**<span style="color: rgb(31, 31, 31);">Critic (价值网络)</span>**<span style="color: rgb(31, 31, 31);"> 用的。</span>

    *   <span style="color: rgb(31, 31, 31);">它引入了一个数学上的辅助项，专门用来抵消掉那些因为样本极少（分母很小）而产生的剧烈波动。</span>

    *   <span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(255, 255, 255);">后面添加的这个控制变量项的期望值为 0（这意味着它不会引入偏差），但它能通过与第一项的波动相互抵消，从而降低整体的方差 。</span></span>

3.  **WIS vs CV:**

    *   **为什么 Actor 用 WIS？** 因为 Actor 的更新是基于**整条轨迹** (\$\tau\$) 的，整条轨迹累积下来的比率 \$\rho(\tau)\$ 方差极大，必须用 WIS 进行归一化。
    *   **为什么 Critic 用 CV？** Critic (E-VFA) 的更新是基于**单步** (State-Action pair) 的。对于单步来说，样本量不如轨迹多，且 WIS 在单步更新中降方差效果不明显。因此，作者专门为 Critic 设计了控制变量 (CV) 方法，利用期望为 0 的特性来精准抵消波动 。

***

## <span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(255, 255, 255);">扩展价值函数近似 (Extended Value Function Approximation, E-VFA)</span></span>

<span style="color: rgb(31, 31, 31);">根据论文第 IV-B 和 IV-C 章节的内容，</span>**<span style="color: rgb(31, 31, 31);">扩展价值函数近似 (Extended Value Function Approximation, E-VFA)</span>**<span style="color: rgb(31, 31, 31);"> 是 SEGAC 算法中用于</span>**<span style="color: rgb(31, 31, 31);">评估</span>**<span style="color: rgb(31, 31, 31);">策略表现并辅助策略更新的关键模块，</span>是一个 **价值网络（Critic），**<span style="color: rgb(31, 31, 31);">它的核心任务是</span>**<span style="color: rgb(31, 31, 31);">评估在当前状态下，给定策略能够准时到达目的地的概率</span>**<span style="color: rgb(31, 31, 31);">。</span>

<span style="color: rgb(31, 31, 31);">以下是 E-VFA 的详细技术解析：</span>

### <span style="color: rgb(31, 31, 31);">1. 核心动机：解决 SOTA 问题的特殊性</span>

<span style="color: rgb(31, 31, 31);">在传统的强化学习中，价值函数（Value Function）通常估计的是“累积期望奖励”。然而，随机准时到达（SOTA）问题有两个显著特点，使得传统方法失效：</span>

*   **<span style="color: rgb(31, 31, 31);">非加性目标 (Non-additive Objective)：</span>**<span style="color: rgb(31, 31, 31);"> SOTA 的目标是最大化“准时到达概率”，这是一个概率值，而不是每一步奖励的简单累加 。</span>

*   **<span style="color: rgb(31, 31, 31);">稀疏奖励 (Sparse Reward)：</span>**<span style="color: rgb(31, 31, 31);"> 只有当车辆最终在预算时间内到达终点时，奖励才为 1，否则为 0。这种稀疏的信号（$\mathbb{I}\{R(\tau) \le T\}$）如果直接用于更新策略，效率极低且方差很大 。</span>

<span style="color: rgb(31, 31, 31);">因此，E-VFA 被设计用来</span>**<span style="color: rgb(31, 31, 31);">显式地估计</span>**<span style="color: rgb(31, 31, 31);">这个概率值，并将其作为策略梯度更新中的</span>**<span style="color: rgb(31, 31, 31);">基线 (Baseline)</span>**<span style="color: rgb(31, 31, 31);">。通过减去这个基线，可以显著降低策略梯度的方差，加速收敛 。</span>

### <span style="color: rgb(31, 31, 31);">2. 理论基础：扩展贝尔曼方程 (Extended Bellman Equation)</span>

<span style="color: rgb(31, 31, 31);">为了能像传统强化学习那样使用时间差分（TD）学习来更新价值，论文推导出了适用于 SOTA 的</span>**<span style="color: rgb(31, 31, 31);">扩展贝尔曼方程</span>**<span style="color: rgb(31, 31, 31);">：</span>

$$
b_{\phi}^{\pi}(s)=\sum_{a}\left(\pi_{\theta}(a|s)\sum_{s^{\prime}}\mathbb{P}[s^{\prime}|s,a]b_{\phi}^{\pi}(s^{\prime})\right)
$$

*   **<span style="color: rgb(31, 31, 31);">定义：</span>**<span style="color: rgb(31, 31, 31);"> $b_{\phi}^{\pi}(s)$ 表示在状态 $s$（包含当前节点、目的地、剩余时间预算）下，遵循策略 $\pi$ 最终能准时到达的概率 。</span>

*   **<span style="color: rgb(31, 31, 31);">递归关系：</span>**<span style="color: rgb(31, 31, 31);"> 当前状态的准时概率，等于对所有可能采取的动作 $a$ 和随后的下一状态 $s'$ 的准时概率进行加权求和 。</span>

*   **<span style="color: rgb(31, 31, 31);">隐含奖励：</span>**<span style="color: rgb(31, 31, 31);"> 注意这个方程中没有显式的奖励项 $r$。奖励信息被隐含在状态转移中（即剩余时间预算 $T(s')$ 的变化）以及边界条件中 。</span>

### <span style="color: rgb(31, 31, 31);">3. 实现机制：边界条件与网络训练</span>

<span style="color: rgb(31, 31, 31);">E-VFA 本质上是一个参数化为 $\phi$ 的多层感知机（MLP）。在训练过程中，它遵循以下逻辑：</span>

*   **<span style="color: rgb(31, 31, 31);">边界条件（Ground Truth）：</span>**

    *   <span style="color: rgb(31, 31, 31);">如果剩余时间预算 $T &#x3C; 0$（超时）：准时概率设为 </span>**<span style="color: rgb(31, 31, 31);">0</span>**<span style="color: rgb(31, 31, 31);">。</span>

    *   <span style="color: rgb(31, 31, 31);">如果当前节点 $i =$ 目的地 $d$（到达）：准时概率设为 </span>**<span style="color: rgb(31, 31, 31);">1</span>**<span style="color: rgb(31, 31, 31);">。</span>

    *   <span style="color: rgb(31, 31, 31);">其他情况：通过神经网络输出预测值 。</span>

*   <span style="color: rgb(31, 31, 31);">更新方式 (On-Policy)：</span><span style="color: rgb(31, 31, 31);">使用 TD 误差进行更新。即让当前的估计值 $b_{\phi}^{\pi}(s)$ 去逼近目标值 $b_{\phi^{-}}^{\pi}(s')$（下一状态的估计值） 。</span>

### <span style="color: rgb(31, 31, 31);">4. 进阶特性：异策略学习与方差缩减</span>

<span style="color: rgb(31, 31, 31);">为了支持 SEGAC 的</span>**<span style="color: rgb(31, 31, 31);">样本高效 (Sample Efficient)</span>**<span style="color: rgb(31, 31, 31);"> 特性，E-VFA 必须能利用行为策略 $\mu$（历史数据）来评估当前策略 $\pi$。</span>

*   <span style="color: rgb(31, 31, 31);">异策略 E-VFA (Off-Policy E-VFA)：</span><span style="color: rgb(31, 31, 31);">引入重要性采样 (Importance Sampling) 来修正分布差异。此时的目标值计算变为：</span>

    $$
    b_{\phi}^{\pi}(s)=\mathbb{E}_{a\sim\mu}\left[\frac{\pi(a|s)}{\mu(a|s)}b_{\phi}^{\pi}(s^{\prime})\right]
    $$

    <span style="color: rgb(31, 31, 31);">其中 $\frac{\pi(a|s)}{\mu(a|s)}$ 是重要性采样比率 。</span>

*   <span style="color: rgb(31, 31, 31);">控制变量 (Control Variate) 降方差：</span><span style="color: rgb(31, 31, 31);">由于重要性采样比率可能非常小（接近0），会导致更新目标极其不稳定。E-VFA 引入了控制变量技术来修正目标值 $y_k$：</span>

    $$
    y_{k}=\underbrace{\frac{\pi(a_{k}|s_{k})}{\mu(a_{k}|s_{k})}b_{\phi^{-}}^{\pi}(s_{k+1})}_{\text{主要项}} + \underbrace{\left(1-\frac{\pi(a_{k}|s_{k})}{\mu(a_{k}|s_{k})}\right)b_{\phi}(s_{k})}_{\text{控制变量项}}
    $$

    \$y\_k\$ 是修正后的目标值（Target Value）， <span style="color: rgb(31, 31, 31);">后一项（控制变量项）的期望值为 0，不会引入偏差，但能有效抵消前一项的剧烈波动，从而稳定训练过程 。</span>

***

## **Actor-Critic (AC)** 架构

<span style="color: rgb(31, 31, 31);">在 SEGAC 算法中，Actor-Critic 架构被用来解决两个核心挑战：</span>**<span style="color: rgb(31, 31, 31);">非加性目标函数</span>**<span style="color: rgb(31, 31, 31);">（不能简单累加奖励）和</span>**<span style="color: rgb(31, 31, 31);">样本效率</span>**<span style="color: rgb(31, 31, 31);">（需要利用历史数据）。</span>

### <span style="color: rgb(31, 31, 31);">1. 角色分工</span>

<span style="color: rgb(31, 31, 31);">在标准的强化学习中，Actor 负责“做动作”，Critic 负责“打分”。在 SEGAC 中，这两个角色的定义针对 SOTA 问题进行了特化：</span>

#### **<span style="color: rgb(31, 31, 31);">(1) Actor (演员/策略网络) $\pi_{\theta}$</span>**

*   **<span style="color: rgb(31, 31, 31);">身份</span>**<span style="color: rgb(31, 31, 31);">：一个多层感知机（MLP），参数为 $\theta$。</span>

*   **<span style="color: rgb(31, 31, 31);">职责</span>**<span style="color: rgb(31, 31, 31);">：</span>**<span style="color: rgb(31, 31, 31);">决策</span>**<span style="color: rgb(31, 31, 31);">。给定当前状态（所在节点、剩余时间、目的地），它输出下一步走哪条边的概率分布 。</span>

*   **<span style="color: rgb(31, 31, 31);">目标</span>**<span style="color: rgb(31, 31, 31);">：最大化从起点到终点的准时到达概率 $J_s(\pi_\theta)$ 。</span>

*   **<span style="color: rgb(31, 31, 31);">痛点</span>**<span style="color: rgb(31, 31, 31);">：由于奖励稀疏（只有最后到了才给1，否则0），直接优化的方差非常大，很容易学偏。</span>

#### **<span style="color: rgb(31, 31, 31);">(2) Critic (评论家/价值网络) $b_{\phi}^{\pi}$</span>**

*   **<span style="color: rgb(31, 31, 31);">身份</span>**<span style="color: rgb(31, 31, 31);">：另一个多层感知机（MLP），参数为 $\phi$。</span>

*   **<span style="color: rgb(31, 31, 31);">职责</span>**<span style="color: rgb(31, 31, 31);">：</span>**<span style="color: rgb(31, 31, 31);">预测</span>**<span style="color: rgb(31, 31, 31);">。它不预测“总分”，而是预测 </span>**<span style="color: rgb(31, 31, 31);">“在当前状态下，按 Actor 现在的水平发挥，能准时到达的概率是多少”</span>**<span style="color: rgb(31, 31, 31);"> 。</span>

*   **<span style="color: rgb(31, 31, 31);">核心技术</span>**<span style="color: rgb(31, 31, 31);">：</span>**<span style="color: rgb(31, 31, 31);">E-VFA (扩展价值函数近似)</span>**<span style="color: rgb(31, 31, 31);">。由于 SOTA 的概率不能像分数一样累加，Critic 使用“扩展贝尔曼方程”来递归地估计这个概率 。</span>

### <span style="color: rgb(31, 31, 31);">2. 交互机制：Actor 和 Critic 如何配合？</span>

<span style="color: rgb(31, 31, 31);">它们的关系可以概括为：</span>**<span style="color: rgb(31, 31, 31);">Critic 设立“及格线”，Actor 努力“超常发挥”。</span>**

#### **<span style="color: rgb(31, 31, 31);">第一步：Critic 学习“常识”</span>**

<span style="color: rgb(31, 31, 31);">Critic 观察 Actor 的历史表现，学习状态 $s$ 的价值 $b(s)$。</span>

*   **<span style="color: rgb(31, 31, 31);">输入</span>**<span style="color: rgb(31, 31, 31);">：状态 $s$（节点、时间预算）。</span>

*   **<span style="color: rgb(31, 31, 31);">输出</span>**<span style="color: rgb(31, 31, 31);">：预测的准时概率。</span>

*   **<span style="color: rgb(31, 31, 31);">训练目标</span>**<span style="color: rgb(31, 31, 31);">：让预测值 $b_{\phi}(s)$ 尽可能接近真实的准时情况。使用了 </span>**<span style="color: rgb(31, 31, 31);">控制变量 (Control Variate)</span>**<span style="color: rgb(31, 31, 31);"> 技术来保证即使利用旧数据（Off-policy）也能准确预测 。</span>

#### **<span style="color: rgb(31, 31, 31);">第二步：Actor 根据“优势”更新</span>**

Actor 在更新策略时，不仅仅看“结果是成功还是失败”，而是看优势 (Advantage)。

在 SEGAC 中，梯度更新公式的核心部分是：

$$
\text{更新幅度} \propto (\underbrace{\mathbb{I}\{R \le T\}}_{\text{实际结果}} - \underbrace{b_{\phi}^{\pi}(s)}_{\text{Critic预测的基线}}) \times \nabla \log \pi
$$

*   **<span style="color: rgb(31, 31, 31);">实际结果 (0或1)</span>**<span style="color: rgb(31, 31, 31);">：这趟跑完了，到底准没准时。</span>

*   **<span style="color: rgb(31, 31, 31);">Critic 基线 (0.0~1.0)</span>**<span style="color: rgb(31, 31, 31);">：Critic 说“这趟本来应该有 80% 概率准时”。</span>

*   **<span style="color: rgb(31, 31, 31);">差值 (Advantage)</span>**<span style="color: rgb(31, 31, 31);">：</span>

    *   <span style="color: rgb(31, 31, 31);">如果实际准时了 (1)，且 Critic 说概率只有 20% (0.2)，差值是 +0.8。Actor 收到强烈的正反馈：</span>**<span style="color: rgb(31, 31, 31);">“这波操作太神了，必须记住！”</span>**

    *   <span style="color: rgb(31, 31, 31);">如果实际准时了 (1)，且 Critic 说概率有 99% (0.99)，差值是 +0.01。Actor 收到微弱反馈：</span>**<span style="color: rgb(31, 31, 31);">“正常发挥，保持就行。”</span>**

<span style="color: rgb(31, 31, 31);">通过减去 Critic 提供的基线，Actor 避免了因为环境本身的随机性（运气好/运气差）而产生的剧烈波动，从而</span>**<span style="color: rgb(31, 31, 31);">降低方差</span>**<span style="color: rgb(31, 31, 31);"> 。</span>

### <span style="color: rgb(31, 31, 31);">3. SEGAC 的特殊之处：“广义”与“样本高效”</span>

<span style="color: rgb(31, 31, 31);">为什么这篇论文叫 </span>**<span style="color: rgb(31, 31, 31);">Sample Efficient Generalized</span>**<span style="color: rgb(31, 31, 31);"> </span>**<span style="color: rgb(31, 31, 31);">Actor Critic</span>**<span style="color: rgb(31, 31, 31);">？因为它对标准 AC 架构做了两个重大改进：</span>

#### **<span style="color: rgb(31, 31, 31);">(1) Generalized (广义化)：适应概率目标</span>**

标准的 AC 算法（如 A2C/A3C）假设目标是“累积奖励”（Reward Sum）。

SEGAC 推导了广义策略梯度定理 (Generalized Policy Gradient Theorem) ，证明了即使目标是“非加性的概率”，只要把 Critic 定义为“成功概率估计器”，AC 的架构依然成立。

#### **<span style="color: rgb(31, 31, 31);">(2) Sample Efficient (样本高效)：利用“老司机”经验</span>**

标准的 AC 通常是 On-Policy（现学现卖），数据用一次就扔，效率低。

SEGAC 是 Off-Policy（异策略） 的。它维护一个“经验池”，里面可能存着“老版本 Actor”甚至“随机策略”跑出来的数据（行为策略 \$\mu\$）。

*   **<span style="color: rgb(31, 31, 31);">难题</span>**<span style="color: rgb(31, 31, 31);">：用老策略的数据更新新策略，会有偏差。</span>

*   **<span style="color: rgb(31, 31, 31);">解决</span>**<span style="color: rgb(31, 31, 31);">：</span>

    *   **<span style="color: rgb(31, 31, 31);">Actor 更新</span>**<span style="color: rgb(31, 31, 31);">：使用 </span>**<span style="color: rgb(31, 31, 31);">加权重要性采样 (WIS)</span>**<span style="color: rgb(31, 31, 31);"> ，根据新老策略的概率比值 $\rho$，给数据加权。老策略觉得好但新策略觉得不好的动作，权重会被降低。</span>

    *   **<span style="color: rgb(31, 31, 31);">Critic 更新</span>**<span style="color: rgb(31, 31, 31);">：使用 </span>**<span style="color: rgb(31, 31, 31);">控制变量 (CV)</span>**<span style="color: rgb(31, 31, 31);"> ，修正因为重要性采样带来的估值波动。</span>

| <!-- --> | <!-- --> | <!-- --> | <!-- --> | <!-- --> |
| ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(239, 239, 239);">组件</span></span>**   | **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(239, 239, 239);">数学符号</span></span>**          | **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(239, 239, 239);">物理含义</span></span>** | **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(239, 239, 239);">训练目标</span></span>**    | **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgb(239, 239, 239);">关键技术</span></span>**                   |
| **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">Actor</span></span>**  | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">$\pi_{\theta}(a\|s$</span></span> | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">导航员</span></span>        | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">最大化准时概率 $J_s$</span></span> | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">广义策略梯度 (GPG) + 加权重要性采样 (WIS)</span></span> |
| **<span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">Critic</span></span>** | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">$b_{\phi}^{\pi}(s)$</span></span> | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">预言家</span></span>        | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">最小化预测误差 MSE</span></span>   | <span style="color: rgb(31, 31, 31);"><span style="background-color: rgba(0, 0, 0, 0);">扩展价值函数 (E-VFA) + 控制变量 (CV)</span></span>   |


***

## 泛化能力 (All-to-All Generalization)

<span style="color: rgb(31, 31, 31);">这是 SEGAC 区别于大多数现有 SOTA（随机准时到达）算法的一个核心亮点。</span>

### <span style="color: rgb(31, 31, 31);">1. 核心痛点：传统方法的局限性</span>

<span style="color: rgb(31, 31, 31);">在 SEGAC 之前，解决 SOTA 问题的算法（无论是基于动态规划还是传统的强化学习）通常存在很大的局限性：</span>

*   **<span style="color: rgb(31, 31, 31);">"One-to-One" (一对一)</span>**<span style="color: rgb(31, 31, 31);">：只能解决从特定起点 $A$ 到特定终点 $B$ 的问题。</span>

*   **<span style="color: rgb(31, 31, 31);">"All-to-One" (多对一)</span>**<span style="color: rgb(31, 31, 31);">：只能解决从任意起点去往</span>**<span style="color: rgb(31, 31, 31);">固定终点</span>**<span style="color: rgb(31, 31, 31);"> $B$ 的问题 。</span>

*   **<span style="color: rgb(31, 31, 31);">后果</span>**<span style="color: rgb(31, 31, 31);">：如果你想换一个目的地（比如从去“医院”改为去“机场”），整个模型必须</span>**<span style="color: rgb(31, 31, 31);">重新训练</span>**<span style="color: rgb(31, 31, 31);">。传统的 One-hot 编码方式使得模型无法理解不同节点之间的拓扑关系，导致无法泛化到未见过的目的地 。</span>

### <span style="color: rgb(31, 31, 31);">2. SEGAC 的解决方案：全对全 (All-to-All)</span>

<span style="color: rgb(31, 31, 31);">SEGAC 提出了一种 </span>**<span style="color: rgb(31, 31, 31);">"All-to-All"</span>**<span style="color: rgb(31, 31, 31);"> 的解决方案，即训练好一个模型后，它可以服务于路网中</span>**<span style="color: rgb(31, 31, 31);">任意起点</span>**<span style="color: rgb(31, 31, 31);">到</span>**<span style="color: rgb(31, 31, 31);">任意终点</span>**<span style="color: rgb(31, 31, 31);">的导航任务，完全不需要重新训练 。</span>

<span style="color: rgb(31, 31, 31);">这一能力主要依赖于 </span>**<span style="color: rgb(31, 31, 31);">节点嵌入 (Node Embedding)</span>**<span style="color: rgb(31, 31, 31);"> 和 </span>**<span style="color: rgb(31, 31, 31);">特征训练 (Feature Training)</span>**<span style="color: rgb(31, 31, 31);"> 模块 。</span>

### <span style="color: rgb(31, 31, 31);">3. 技术实现原理</span>

A. **<span style="color: rgb(31, 31, 31);">节点嵌入 (Node Embedding)</span>**

传统的强化学习喜欢用 One-hot 编码（比如节点 1 是 \[1,0,0...]，节点 2 是 \[0,1,0...]）。这种表示方式下，节点之间是正交的，毫无关联。

SEGAC 引入了一个 随机嵌入函数 (Random Embedding Function) \$\varphi\$，将路网中的每个节点映射为一个压缩的 \$d\$ 维实值向量 。

*   <span style="color: rgb(31, 31, 31);">状态表示：车辆的状态 $s$ 不再是简单的 ID，而是由“当前节点向量”、“目的地节点向量”和“剩余时间”拼接而成：</span>

    $$
    s_{i}=[\varphi(\psi(i)); \varphi(\psi(d)); T_{i}]
    $$

    <span style="color: rgb(31, 31, 31);">这是一个 $(2d+1)$ 维的实值向量 。</span>

B. **<span style="color: rgb(31, 31, 31);">特征训练 (Feature Training)</span>**

这是最精妙的一步。这些代表节点的 \$d\$ 维向量，初始时是随机生成的（没有意义）。

但是，在 SEGAC 的训练过程中，这些节点向量本身也被视为网络参数的一部分 。

*   **<span style="color: rgb(31, 31, 31);">同步更新</span>**<span style="color: rgb(31, 31, 31);">：当你使用梯度下降更新 Actor 或 Critic 网络时，误差不仅回传给神经网络的权重，也</span>**<span style="color: rgb(31, 31, 31);">回传给输入的节点向量 $s_i$</span>**<span style="color: rgb(31, 31, 31);"> 。</span>

*   **<span style="color: rgb(31, 31, 31);">结果</span>**<span style="color: rgb(31, 31, 31);">：随着训练的进行，这些节点向量会自动学习到路网的拓扑结构和特征（例如，相近的节点会有相似的向量表示）。</span>

### <span style="color: rgb(31, 31, 31);">4. 实际效果：冷启动 (Cold Start)</span>

<span style="color: rgb(31, 31, 31);">得益于上述机制，SEGAC 具备了 </span>**<span style="color: rgb(31, 31, 31);">冷启动 (Cold Start)</span>**<span style="color: rgb(31, 31, 31);"> 导航能力 。</span>

*   **<span style="color: rgb(31, 31, 31);">场景</span>**<span style="color: rgb(31, 31, 31);">：假设你在训练时只教过模型怎么去“市中心”和“火车站”。</span>

*   **<span style="color: rgb(31, 31, 31);">测试</span>**<span style="color: rgb(31, 31, 31);">：现在你突然要求模型去一个从未训练过的“公园”。</span>

*   **<span style="color: rgb(31, 31, 31);">表现</span>**<span style="color: rgb(31, 31, 31);">：因为模型已经学习了路网中所有节点的嵌入特征（Embedding），它理解“公园”在路网中的位置以及如何到达那里。因此，它能直接输出高质量的路由策略，而不需要针对“公园”这个新目的地重新训练 。</span>

### <span style="color: rgb(31, 31, 31);">5. 实验验证</span>

<span style="color: rgb(31, 31, 31);">在论文的实验部分（Section V-C），作者在一个包含 100 个 OD 对（起点-终点对）的集合中进行了测试：</span>

*   **<span style="color: rgb(31, 31, 31);">训练</span>**<span style="color: rgb(31, 31, 31);">：只用了前 50 个 OD 对进行训练。</span>

*   **<span style="color: rgb(31, 31, 31);">测试</span>**<span style="color: rgb(31, 31, 31);">：用剩下的 50 个</span>**<span style="color: rgb(31, 31, 31);">从未见过</span>**<span style="color: rgb(31, 31, 31);">的 OD 对进行测试。</span>

*   **<span style="color: rgb(31, 31, 31);">结果</span>**<span style="color: rgb(31, 31, 31);">：SEGAC 在这些未见过的任务上依然能迅速达到很高的准时到达概率（例如在 Anaheim 路网中，100 个 episode 内就达到了 50% 的准时率），验证了其强大的泛化能力 。</span>

***

###
