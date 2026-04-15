# GE-DDRL 解析

According to a document from **November 2023** (IEEE T-ITS), *GE-DDRL: Graph Embedding and Deep Distributional Reinforcement Learning for Reliable Shortest Path* 这篇论文的核心目标，是做一个“通用（universal）+ 规模无关（scale-free）+ 可泛化到新目的地（all-to-all）”的可靠路径规划框架：先用**分布式强化学习**学到“走这条策略总旅行时间的**完整分布**”，再针对不同可靠性指标（SOTA / α-reliable / mean-std）从这个分布里读出想要的最优动作。其总体框架与三类目标函数在文中明确给出。

***

## 1. 核心概念与术语通俗化

### 1.1 Reliable Shortest Path（RSP，可靠最短路）

**专业定义**：在随机路网中找一条路径/策略，使得某种“可靠性指标”最优。论文将主流 RSP 指标概括为三类：

*   **SOTA**：准时到达概率最大
*   **α-reliable**：某个高置信分位数（比如 90% 分位）到达时间最小
*   **mean-std**：期望时间 + 风险惩罚（标准差）最小

**类比**：同一条通勤路线，你可以追求

*   “**别迟到**”（SOTA）
*   “**最糟也要多快**”（α-reliable，像“90% 情况下我能在 t 分钟内到”）
*   “**平均快且别太飘**”（mean-std）

***

### 1.2 Distributional Reinforcement Learning（DRL，分布式强化学习）

**专业定义**：传统 RL 学的是回报的**期望** ( \mathbb{E}\[G] )；DRL 学的是回报随机变量的**完整分布** (Z)。论文用分布式 Bellman 递推：

$$
Z^\pi(s,a) \overset{d}{=} r(s,a) + \gamma Z^\pi(s',a')
$$

其中“$\overset{d}{=}$”表示**分布相同**（不是数值相等）。

**类比**：

*   传统 RL 像只记“通勤平均 35 分钟”；
*   DRL 像你拿到“通勤时间直方图/分位数曲线”，知道“50% 在 30 分钟内、90% 在 50 分钟内”，于是你能按“别迟到/别超时/别风险大”选路线。

***

### 1.3 Graph Embedding（图嵌入，Skip-Gram）

**专业定义**：把“离散节点 ID”压缩成 (d) 维实向量 (\phi(s))，保留图的邻近关系。论文用 Skip-Gram 最大化共现概率：

$$
\max_\phi \sum_{\mu\in V} \log P(\phi(N(\mu)) \mid \phi(\mu))
$$

并给了一个非常抽象但清晰的伪代码（Algorithm 3）描述如何更新 embedding。

**类比**：把每个路口变成一个“地理性格向量”，让“靠得近、经常被一起走到”的路口向量更像。这样模型就不再死记硬背“节点 314”，而是学会“这类节点像高速口/主干路节点”。

***

### 1.4 FPN-QVN（分位点提议网络 + 分位值网络）

**专业定义**：论文采用 FPN-QVN（源自 FQF/FPN-QVN 思路）来参数化分布：

*   **FPN** 学习分位点位置  $\tau$ （哪些分位更该精细刻画）

*   **QVN** 学习这些分位点对应的分位值  $\theta$ （即  $F_Z^{-1}(\tau)$ ）

QVN 的训练用 **Huber quantile regression loss**，并明确写出了 $\delta_{ij}$（TD 误差）和损失形式；FPN 的目标是最小化 Wasserstein-1 距离表达。

**类比**：你画一条“通勤时间 CDF 曲线”。

*   FPN 决定“我该在哪些横坐标（分位）上重点画点”（比如更关心尾部风险，就在高分位密一点）；
*   QVN 决定“这些点的纵坐标（具体分钟数）”。

***

## 2. Methodology 深度拆解（核心）

### 2.1 论文到底在解决什么“难点”？

传统 RSP 算法常见两大痛点：

1.  **只解决一个目标**：SOTA/mean-std/α-reliable 往往各自一套算法；
2.  **规模随图增长**：在线决策要做 DP/卷积/优化，城市级路网很难秒级响应。

GE-DDRL 的主张是：

*   我只要学到“从任意节点出发、按某策略走到目的地的总旅行时间分布 (Z^\pi)”
*   那么**任何**基于分布的可靠性指标，都能从分布里直接算出来，再做策略改进
*   在线只需“前向一次网络”就能选动作，所以宣称 scale-free（在线时间/内存不随路网线性增长）。

***

### 2.2 从 RSP 到 DRL：状态、动作、奖励怎么定义？

论文给了明确映射（Table II 的文字解释）：

*   state = 当前节点 (s)（目的地为吸收态）

*   action = 走哪条边 (a)

*   reward = 该边一次采样到的旅行时间  $c_{ij}$

*   transition = 确定性到达边的终点

*   $\gamma=1$ （路网累计时间）

从而：

*   $Z^\pi(s,a)$  就是“从节点 (s) 走边 (a)，再按策略走到目的地的总时间分布”。

***

### 2.3 “通用性”怎么落地：三类目标函数统一写法

论文在 DRL 视角下把三类 RSP 目标都写成“对 $Z^\pi(s)$ 的不同读取方式”：

1.  **SOTA**（准时概率最大）

    $$
    \max_\pi \mathbb{P}\big[Z^\pi(s)\le T\big]
    $$

2.  **α-reliable**（分位时间最小）

    $$
    \min_{\pi,t} t \quad \text{s.t. } \mathbb{P}[Z^\pi(s)\le t]\ge \alpha
    $$

3.  **mean-std**（均值-标准差权衡）

    $$
    \min_\pi  \mathbb{E}[Z^\pi(s)] + \zeta \sigma\left(Z^\pi(s)\right)
    $$

**一句话理解**：\
GE-DDRL 并不是直接学“准时概率”或“均值方差”，而是学“总时间分布”；学到分布后，上面三种指标只是**读取分布的不同函数**。

***

### 2.4 算法流水线

论文的 Algorithm 1 给了整体循环（先 skip-gram，再 FPN-QVN，再生成轨迹，再回流训练）。把它翻译成更“工程脑”的中文逻辑：

1.  **收集轨迹**：用随机游走/当前策略在图上跑，得到节点序列集合  $\mathcal{T}$ 。

2.  **图嵌入（Skip-Gram）**：用  $\mathcal{T}$  训练节点向量  $\phi(s)$ （Algorithm 3）。

3.  **分布学习（FPN-QVN）**：输入  $\phi(s)$  与经验元组 (s,a,r,s')，学习  $Z^\pi(\phi(s),a)$  的近似分布参数  $(\tau,\theta)$ 。

4.  **策略改进（GPI）**：对每个候选动作 (a)，从其分布 (Z(s,a)) 计算对应目标（SOTA/α/mean-std）的 obj 值，然后用 ε-greedy 选最优动作（论文在 tabular DRL 与 FPN-QVN 两处都强调同样的改进方式）。

5.  **循环**：用新策略再采样，继续更新 embedding 与分布网络。

***

## 3. 公式与变量注解（含“为什么这样设计”）

### 3.1 三类 RSP 数学原问题（path-based 视角）

论文在 Section III-B 给了三类问题的经典形式：

*   SOTA：

    $$
    \max_{x\in P_{od}} \mathbb{P}(c_x \le T)
    $$

*   α-reliable：

    $$
    \min_{x,t} t   \text{s.t. }\mathbb{P}(c_x\le t)\ge \alpha, x\in P_{od}
    $$

*   mean-std：

    $$
    \min_{x\in P_{od}} \mu_x + \zeta \sigma_x
    $$

**变量表**（这组公式里最常用的符号）

*   (x)：路径（通常用边-路径关联的0/1向量表示）
*   (P\_{od})：从 origin 到 destination 的可行路径集合
*   (c\_x)：路径总旅行时间（随机变量）
*   (T)：时间预算/截止时间
*   (\alpha)：置信水平（分位约束）
*   (\mu\_x,\sigma\_x)：路径总时间的均值与标准差
*   (\zeta)：风险厌恶系数（越大越怕波动）

***

### 3.2 分布式 Bellman 方程（DRL 核心递推）

$$
Z^\pi(s,a) \overset{d}{=} r(s,a)+\gamma Z^\pi(s',a')
$$

**变量表**

*   (Z^\pi(s,a))：从 ((s,a)) 出发的“总旅行时间”的分布（随机变量的分布）
*   (r(s,a))：单步旅行时间样本（走一条边的耗时）
*   (s')：执行动作后的下一个节点
*   (a'\sim \pi(\cdot|s'))：下一个节点按策略选的动作
*   (\gamma)：折扣（路网用时间累加，文中强调通常 (\gamma=1)）

**为什么这样设计**：路网总时间 = 当前边耗时 + 后续剩余路程耗时；但这里“耗时是随机的”，所以递推对象必须是“分布”而不是标量均值。

***

### 3.3 Skip-Gram 目标（图嵌入）

$$
\max_\phi \sum_{\mu\in V} \log P(\phi(N(\mu)) \mid \phi(\mu))
$$

**变量表**

*   $V$ ：节点集合

*   $\mu$ ：中心节点（类比 NLP 的中心词）

*   $N(\mu)$ ：上下文邻居节点集合（来自随机游走序列的窗口）

*   $\phi(\cdot)\in\mathbb{R}^d$ ：节点嵌入向量

**为什么这样设计**：你希望“在轨迹里经常相邻出现”的节点在向量空间里更相近，从而让策略/价值分布网络具备“按结构泛化”的可能。

***

### 3.4 FPN-QVN 的核心损失（分布逼近）

论文在 Appendix B 给出了两个关键部分：

**(1) FPN 用 Wasserstein-1 距离作为目标的一部分：**

$$
W_1(Z,\theta,\tau)=\sum_{i=1}^{N}\int_{\tau_{i-1}}^{\tau_i}\big|F_Z^{-1}(t)-\theta_i\big|dt
$$

并说明对 $\tau$ 求导来更新 FPN。

**(2) QVN 用 Huber Quantile Regression Loss：**

$$
\rho^{\kappa}{\tau}(\delta{ij})=\left|\tau-\mathbf{1}{\delta_{ij}\le 0}\right|\frac{L_{\kappa}(\delta_{ij})}{\kappa}
$$

$$
L_{\kappa}(\delta)=\begin{cases}\frac12 \delta^2, & |\delta|\le \kappa\\kappa(|\delta|-\frac12\kappa), & \text{otherwise}\end{cases}
$$

$$
\delta_{ij}= r+\gamma\theta_i(s',a')-\theta_j(s,a)
$$

并给出总损失

$$
L(s,a)=\frac{1}{N}\sum_{i=1}^{N}\sum_{j=1}^{N}\rho^{\kappa}{\tau}(\delta{ij})
$$

**变量表（这部分很关键）**

*   (N)：分位数个数
*   (\tau\_i)：第 (i) 个分位点位置（FPN 输出，(\tau\_0=0,\tau\_N=1)）
*   (\theta\_i(s,a))：第 (i) 个分位值（QVN 输出，近似 (F\_Z^{-1}(\cdot))）
*   (\delta\_{ij})：分位回归版 TD 误差
*   (\kappa)：Huber 阈值，控制对异常值的鲁棒性

**为什么这样设计**：

*   Wasserstein 距离对“分布形状”的度量更友好，特别适合“时间分布”这种可能偏态、长尾的随机变量；
*   分位回归让模型直接学分位数，比固定直方图更灵活；
*   FPN 让分位点“自动挪到更需要分辨率的区域”（例如尾部风险）。

***

## 4. 实验结论与洞察

### 4.1 他们在哪些网络上验证？

论文做了两层验证：

1.  **Sanity check（玩具网络）**：拆解 tabular DRL、分布演化、skip-gram 训练过程、FPN-QVN CDF 学习过程等。
2.  **真实/大型网络性能对比**：六个网络：

*   Sioux Falls (SFN)
*   Eastern Massachusetts (EM)
*   Anaheim (AN)
*   Barcelona (BN)
*   Chengdu (CN)
*   Minnesota (MN)\
    并在 Table V 给网络规模（节点/边数）。

此外，它还在 SFN 上用 Monte Carlo 得到“真 CDF”，展示 GE-DDRL 的估计 CDF 从第 20 回合到第 2000 回合逐步逼近真值。

***

### 4.2 数据怎么处理/怎么采样？

对前四个公开网络（SFN/EM/AN/BN），他们使用公开的**边均值时间**，并用一个系数随机生成标准差：\
\[\
\sigma\_{ij} = \text{Uniform}(0,\kappa)\cdot \mu\_{ij},\quad \kappa=0.3\
]\
再假设边旅行时间服从**截断高斯**来采样；Chengdu 使用公开真实样本；Minnesota 没有旅行时间就随机赋值。

***

### 4.3 性能与“通用性”的证据

*   论文明确说：在六个网络上，针对三类目标（SOTA/mean-std/α-reliable），分别与对应 benchmark 组比较。
*   同时强调：GE-DDRL 假设独立且平稳的旅行时间分布，而一些 benchmark 覆盖更复杂设定（如 DOT 处理时变；GP3 处理空间相关）——这点很重要：**GE-DDRL 的卖点不是“在复杂假设下最强”，而是“足够好 + 很快 + 通用”。**

论文对自己的定位有一句非常直白的总结：GE-DDRL 提供 “up-to-standard but not always the best performance”，优势在于通用性与在线反应速度（秒级甚至小于 1 秒）。

***

### 4.4 “all-to-all / 泛化到新目的地”怎么验证？

他们在 SFN 上随机选 50 个 OD 做训练，再用另 50 个 OD 直接测试，报告训练 OD vs 测试 OD 的平均 Opt value（引用 Eq.(19)/(20) 的定义），并指出对“未见过的目的地节点”也能得到正的 Opt value（即仍然是“合理解”）。

***

## 5. 你读这篇论文时，建议抓住的三条“主线洞察”

1.  **把“目标函数多样性”从算法层搬到“读取分布”的层**\
    学到 (Z^\pi) 之后，SOTA/α/mean-std 都只是对分布的不同函数读取。
2.  **图嵌入的角色：让“目的地/节点”不再是 one-hot 的死记硬背**\
    Skip-Gram 把节点压成向量 (\phi(s))，DRL 网络就能对“相似结构节点”泛化。
3.  **FPN-QVN 的工程含义：把“分布拟合”做成可训练、可自适应分辨率**\
    不是固定 51 桶直方图，而是“分位点会自己挪”，对长尾/偏态的旅行时间尤其关键。

***

*   GE-DDRL 的 all-to-all 靠的是 **graph embedding + distributional critic**；
*   SEGAC 的 all-to-all 靠的是 **node embedding + generalized actor-critic（非加性目标）**；\
    两者在“泛化手段/训练信号稀疏/离策略稳定性”上有非常值得对照的点。
