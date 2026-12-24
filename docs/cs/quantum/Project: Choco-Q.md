# Choco-Q 与带约束二值优化问题

<br><br><br>

本次我选择的是 HPCA 2025 的 [Choco-Q: Commute Hamiltonian-based QAOA for Constrained Binary Optimization](https://doi.org/10.1109/HPCA61900.2025.00031). 文章讨论的是如何用 QAOA（Quantum Approximate Optimization Algorithm）求解带线性约束的二值优化问题。

结合论文和 [Choco-Q 的实现](https://github.com/JanusQ/Choco-Q)，这次我主要想弄清楚以下四个问题：

1. **什么是带约束的二值优化，有哪些应用场景？** 以设施选址、图着色和 K 划分为例，分析各自的决策变量、目标函数和约束条件。
2. **已有的 QAOA 方案如何处理约束，各自存在哪些问题？** 主要分析 Penalty-based QAOA 的惩罚系数为什么难选，Cyclic Hamiltonian-based QAOA 能直接处理哪些约束，以及二者为什么难以满足约束。
3. **Choco-Q 提出了什么新的求解思路，采用了哪些优化方法？** 先看如何使驱动哈密顿量与约束算符对易，再讨论哈密顿量串行化、等价分解和变量消除等优化手段。
4. **Choco-Q 的实际效果如何？** 比较各方法的可行率、成功率和电路深度，再对照论文的真机测试（这个我确实没法实际复现），分析在实际设备上求解时还存在哪些问题。

<div markdown="1" id="report-questions">

**有一些问题是从论文中引申出来的，做了一些分析与思考：**

1. 什么是带约束的二值优化？ [问题定义](#q-cbo-problem) 不等式约束怎么处理？ [松弛变量](#q-slack-variables)
2. 如何利用对易哈密顿量缩小 QAOA 的搜索空间？ [搜索空间如何缩小](#q-search-space)
3. 什么是 Objective Hamiltonian？ [目标哈密顿量](#q-objective-hamiltonian) 什么是 Driver Hamiltonian？ [驱动哈密顿量](#q-driver-hamiltonian) 把矩阵置于 $e^{A}$ 指数上有什么含义和作用？ [矩阵指数](#q-matrix-exponential)
4. 为什么 Driver Hamiltonian 要与约束算符对易？ [对易关系](#q-constraint-preservation) 对易保证了什么？ [保持可行性](#q-feasible-subspace)
5. 满足什么条件可以让局部演化算符对易，即 $[ T_c(u), T_c(v)] = 0$？ [对易判定](#q-one-way-commutation)
6. Driver Hamiltonian 串行化为局部演化，依然保持着什么性质？ [串行化保持的性质](#q-serialization)
7. 为什么 Driver Hamiltonian 中的局部演化要分解成论文中的形式？ [相位门分解](#q-spectral-phase-gate) 有什么底层逻辑？ [本征子空间](#q-local-eigenspaces)
8. 多控相位门的分组操作似乎可以看成“AND 逻辑”？ [分组控制与 AND](#q-phase-control)
9. 变量消除的 advantage 与 disadvantage？ [收益](#q-elimination-benefits) [开销](#q-elimination-costs)
10. 从图论的角度分析 Choco-Q 为什么有些情况下 optimal state 的命中率为 0？ [不可达的原因](#q-unreachable)
11. 如何解决问题 10？ [补充翻转方向](#q-extra-direction)
12. Choco-Q 为什么在理想模拟与真机上的效果差异这么大？ [真机误差分析](#q-hardware-noise)

</div>

------

<br><br>

## 一、问题分析 { #q-cbo-problem }

带约束的二值优化（Constrained Binary Optimization, CBO）要求每个决策变量只能取 0 或 1，在满足约束的前提下，使目标函数最小或最大。本文用 $Cx=c$ 表示 $m$ 条线性等式约束。把需要保留的不等式用松弛变量改写成等式后，$x$ 包含原变量和新增的松弛位，共 $n$ 个二值变量。 以最小化为例，

$$
\begin{gathered}
\mathcal F=\{x\in\{0,1\}^n:Cx=c\},\\
x_{\rm opt}\in\arg\min_{x\in\mathcal F} f(x).
\end{gathered}
$$

$C$ 是 $m\times n$ 的系数矩阵，$c$ 是右端常数列。$C_j$ 表示第 $j$ 行，$C_{ji}$ 表示这一行的第 $i$ 个系数。因此 $(Cx)_j=C_jx=\sum_i C_{ji}x_i$ 就是把当前方案代入第 $j$ 条约束后，等号左边的值。第 2.2 节再把它和约束算符 $\hat C_j$ 联系起来。

图 1 对应论文 Fig. 7 中的三类问题，均具有实际的应用场景。Facility location 问题 -> 仓储配送要决定在哪里开设仓库。Graph coloring 问题 -> 排考时，可以把考试看作顶点，把时段看作颜色，有共同考生的两场考试就不能同色。K-partition 问题 -> 给每台机器分配固定数量的任务，同时尽量把相互干扰的任务分开。

<figure markdown id="fig-models">
  ![设施选址中一家仓库服务两个需求点，图着色的三种颜色权重分别为 10、20、11，两个顶点共用颜色 3，K 划分中两台机器的容量均为 2](graph_related/three_cbo_models.svg){ width="910" }
  <figcaption>图 1　三类问题各取一个可行方案，计算目标函数值</figcaption>
</figure>

### 1.0 线性不等式引入松弛变量 { #q-slack-variables }

对整数系数的线性约束，松弛量是左边与界限之间的非负整数差额。若左边不得超过 $b$，就加上差额 $s$. 若左边至少为 $b$，就减去超出的量 $t$. 原来已经是等式的约束直接保留，不需要引入松弛变量。

$$
\begin{aligned}
a^\mathsf{T}x\le b &\iff \exists\,s\ge 0\quad\text{s.t.}\quad a^\mathsf{T}x+s=b,\\
a^\mathsf{T}x\ge b &\iff \exists\,t\ge 0\quad\text{s.t.}\quad a^\mathsf{T}x-t=b.
\end{aligned}
$$

考虑四个二值变量，以及三条共用变量的约束，

$$
\left\{
\begin{aligned}
3x_1-2x_2+5x_3+2x_4 &\le 6,\\
2x_1+4x_2-x_3+3x_4 &\ge 3,\\
x_2+x_3 &=1.
\end{aligned}
\right.
$$

第一行左边最小为 $-2$，差额 $s$ 最多为 $8$. 第二行左边最大为 $9$，超出的量 $t$ 最多为 $6$. 因此可分别用四个和三个二值位表示它们，因为可以用 1、2、4、8 这样的系数来表示二进制编码，
{: #slack-expanded }

$$
\begin{aligned}
s&=s_0+2s_1+4s_2+8s_3, \\ 
&\hookrightarrow 3x_1-2x_2+5x_3+2x_4+s_0+2s_1+4s_2+8s_3 = 6,\\
t&=t_0+2t_1+4t_2, \\
&\hookrightarrow 2x_1+4x_2-x_3+3x_4 -(t_0+2t_1+4t_2)=3.
\end{aligned}
$$

按 $x_1,\ldots,x_4$、$s_0,\ldots,s_3$、$t_0,\ldots,t_2$ 的顺序拼成 11 位的 $\tilde x$. 三条约束统一写成 $C\tilde x=c$，其中 $c=(6,3,1)^\mathsf{T}$，系数矩阵为：
{: #slack-coefficients }

$$
\small C=\begin{pmatrix}
3&-2&5&2&1&2&4&8&0&0&0\\
2&4&-1&3&0&0&0&0&-1&-2&-4\\
0&1&1&0&0&0&0&0&0&0&0
\end{pmatrix}.
$$

取 $(x_1,x_2,x_3,x_4)=(0,1,0,0)$，算得 $s=8,\ t=1$. 若把 $x_4$ 从 0 改为 1，前两行的原变量部分分别增加 2 和 3，所以差额随之变为 $s=6,\ t=4$. 令 $u$ 为这次操作前后完整 11 位向量的差。把原变量和松弛位的贡献一起算进去，就得到第 2.3 节的翻转条件 u:

$$
\begin{aligned}
Cu&=\big(2+(6-8),\,3-(4-1),\,0\big)^\mathsf{T}\\
&=\mathbf{0}.
\end{aligned}
$$

这其实就是后面 u 的由来。

----

<br>

### 1.1 设施选址问题（FLP）

Facility Location Problem 要决定开设哪些仓库，以及每个需求点由哪一家仓库供货。设有 $p$ 个候选仓库、$q$ 个需求点。$o_j=1$ 表示开设仓库 $j$，$s_{ij}=1$ 表示需求点 $i$ 由仓库 $j$ 供货。开设费用为 $a_j$，相应的供货费用为 $b_{ij}$，则，

$$
\begin{aligned}
\min\quad &\sum_{j=1}^{p}a_jo_j
 +\sum_{i=1}^{q}\sum_{j=1}^{p}b_{ij}s_{ij}\\
\text{s.t.}\quad &\sum_{j=1}^{p}s_{ij}=1 &&(\forall i),\\
&s_{ij}\le o_j &&(\forall i,j).
\end{aligned}
$$

**无论给几个需求点供货，同一家仓库的开设费用都只付一次。** 图 1(a) 中方框上方是开设费用，箭头旁是供货费用。两个需求点都由 $W_1$ 供货，总费用为 $19+6+12=37$. 如果只把 $d_2$ 改由 $W_2$ 供货，供货费用从 12 降到 8，却要多付 14 的开设费用，总费用反而变成 $19+14+6+8=47$.

为了写成 $Cx=c$，addConstr( ) 用一个松弛变量 $t_{ij}$ 把第二类约束改写为，

$$
-o_j+s_{ij}+t_{ij}=0.
$$

因为 $o_j-s_{ij}$ 在可行解中只能取 0 或 1，一个 bit 就够了。上面这次换仓库，除了把 $s_{21}$ 改为 0、$s_{22}$ 改为 1，还要开设 $W_2$，令 $o_2=1$. 此时 $W_1$ 不给 $d_2$ 供货，$W_2$ 不给 $d_1$ 供货，两个松弛变量 $t_{21},t_{12}$ 都要从 0 变成 1. 换一个需求点的供货方，一共改了五个 bit.

-----

<br>

### 1.2 图着色问题（GCP）

论文中的 Graph Coloring Problem 给每种颜色规定了费用。对应到排考上，就是每启用一个时段要付一次场地费。设图为 $G=(V,E)$，有 $r$ 种颜色可选。令 $x_{ik}=1$ 表示顶点 $i$ 使用颜色 $k$，$w_k$ 为这种颜色的费用。要求每个顶点恰好选一种颜色，相邻顶点不能同色，

$$
\begin{aligned}
\min\quad &\sum_{k=1}^{r}w_k\left[1-\prod_{i\in V}(1-x_{ik})\right]\\
\text{s.t.}\quad &\sum_{k=1}^{r}x_{ik}=1\quad (i\in V),\\
&x_{ik}+x_{jk}\le 1\quad ((i,j)\in E,\ \forall k).
\end{aligned}
$$

只要有一个顶点用了颜色 $k$，乘积中就有一项为 0，整项费用为 $w_k$. **同一种颜色用一次和用多次的费用相同**，这个比较特殊。图 1(b) 上方标出了三种颜色的权重。颜色 2 未使用，顶点 2、3 共用颜色 3，因此只计颜色 1 和 3 的费用，共 $10+11=21$.

对每条边和每种颜色，代码都用一个松弛变量把不等式改写成 $x_{ik}+x_{jk}+t_{ijk}=1$. 因此，给顶点 $i$ 换色时，与它相连的多条边都可能需要修改松弛变量。

----

<br>

### 1.3 K 划分问题（KPP）

K-Partition Problem 中，第 $k$ 组有 $m_k$ 个顶点，$\sum_k m_k=|V|$. $x_{ik}=1$ 表示顶点 $i$ 属于第 $k$ 组。以任务间的干扰代价为边权 $w_{ij}$，按论文 Fig. 7(c) **最大化跨组边权之和**，

$$
\begin{aligned}
\max\quad &\sum_{(i,j)\in E}w_{ij}\left(1-\sum_{k=1}^{K}x_{ik}x_{jk}\right)\\
\text{s.t.}\quad &\sum_{k=1}^{K}x_{ik}=1 &&(\forall i),\\
&\sum_{i\in V}x_{ik}=m_k &&(\forall k).
\end{aligned}
$$

两个端点同组时，内层和为 1，这条边就不计入目标值。若分成 $\{1,3\}$ 和 $\{2,4\}$，只有权重为 15 的边跨组。图 1(c) 中，两台机器的容量均为 2，每台恰好分配两个任务。交换顶点 2 和 3，得到图中的划分。三条边都跨组，目标值从 15 增加到 $2+15+10=27$.

把 $x_{ik}$ 排成矩阵，每行之和为 1，每列之和为 $m_k$. 单独移动一个顶点会改变两列的和。交换分属两组的顶点则只需同时翻转四个 bit，即四个元素，

$$
\begin{pmatrix}1&0\\0&1\end{pmatrix}
\ \longleftrightarrow\
\begin{pmatrix}0&1\\1&0\end{pmatrix}.
$$

两种方案 $x,y$ 的行和、列和相同。令 $u=y-x$，就有 $Cu=Cy-Cx=0$.

------

<br><br>

## 二、算法原理

### 2.1 约束在 QAOA 的哪一步起作用

QAOA 的一层先用目标哈密顿量（objective Hamiltonian）给方案加相位，再用驱动哈密顿量（driver Hamiltonian）混合振幅。三种方法的区别在于，哪些约束由驱动直接保证，哪些靠惩罚项处理。靠惩罚项处理的约束，电路仍可能测出不满足它们的赋值。以下针对某一个问题，第一步的分析是 Penalty-based 下的状态数，第二部分析是 Cyclic Hamilton-based 下的状态数，最后是 Choco-Q 下的状态数。

**设施选址（FLP）.** 图 1(a) 有 3 家候选仓库和 2 个需求点。3 个开设位、6 个供货位和 6 个松弛位共 15 位，所以有 $2^{15}=32768$ 种赋值。若每个需求点恰好选一家仓库，两个需求点各有 3 种选择，开设位和松弛位仍有 9 位可自由取值，共 $3^2\times 2^9=4608$ 种。再要求只能由已开设的仓库供货，开 1、2、3 家仓库时分别有 $3\times1^2$、$3\times2^2$、$1\times3^2$ 种开设与供货的组合。此时松弛位由开设和供货情况唯一确定，共 $3+12+9=24$ 种可行赋值。

**图着色（GCP）.** 图 1(b) 有 3 个顶点、1 条边和 3 种可选颜色。每个顶点有 3 个选色位，唯一的一条边还需要 3 个松弛位，共 12 位，所以有 $2^{12}=4096$ 种赋值。若每个顶点恰好选一种颜色，三个顶点各有 3 种选法，3 个松弛位仍可自由取值，共 $3^3\times 2^3=216$ 种。再要求相邻顶点不同色，顶点 1 有 3 种选法，顶点 2 剩 2 种，孤立的顶点 3 仍有 3 种。松弛位随选色确定，共 $3\times2\times3=18$ 种可行赋值。

**K 划分（KPP）.** 图 1(c) 有 4 个顶点和 3 条边，要分给 2 台机器。每个顶点各有两个 bit，共 8 位，所以有 $2^8=256$ 种赋值。由于每个顶点只选一台机器，即 $x_{i1}+x_{i2}=1$，剩 $2^4=16$ 种。再要求两台机器各分到两个顶点，只剩 $\binom42=6$ 种。

**<span id="q-search-space">搜索空间如何缩小？</span>** Choco-Q 从可行解出发。目标演化只添加相位，驱动哈密顿量与各约束算符对易，因此理想演化的振幅都留在可行子空间。图 2 按各方法的驱动所保证的约束统计状态数，可以看到 Choco-Q 使用与约束对易的驱动显著缩小 QAOA 的搜索空间。

<figure markdown id="fig-methods">
  ![按图 1 的三个算例，Penalty、Cyclic 和 Choco-Q 的驱动约束分别允许 FLP 的 32768、4608、24 种赋值，GCP 的 4096、216、18 种赋值，KPP 的 256、16、6 种赋值](graph_related/constraint_mixing_spaces.svg){ width="910" }
  <figcaption>图 2　按驱动保证的约束下的状态数</figcaption>
</figure>

| 方法 | 哪些约束要加罚 | 电路怎样混合振幅 |
| :--- | :--- | :--- |
| Penalty-based QAOA | 所有约束 | 各个 qubit 分别作 $R_X$ 旋转 |
| Cyclic Hamiltonian-based QAOA | 环形交换未保证的约束 | 在组内沿环交换 0 和 1 |
| Choco-Q | 无需加罚 | 从可行解出发，按 $Cu=0$ 联合翻转 |

------

#### **Penalty-based QAOA**

对于最小化问题，可以改为最小化 $F(x)=f(x)+\lambda\sum\limits_j(C_jx-c_j)^2$. 以 KPP 中一个顶点只能选两个组中的一个为例，记这两个 bit 为 $x_1,x_2$. 利用 $x_i^2=x_i$，有，

$$
(x_1+x_2-1)^2=1-x_1-x_2+2x_1x_2.
$$

00 和 11 各加 $\lambda$，01 和 10 不加罚。把变量换成 $(I-Z_i)/2$ 后，对应的惩罚哈密顿量是 $\lambda(I+Z_1Z_2)/2$. 对于最大化问题，可以先把目标函数取负，再按最小化问题处理。

**若 $\lambda$ 太小，违反约束省下的费用可能超过罚款。增大 $\lambda$ 不会改变两个可行方案的费用差。把整个目标按取值范围归一化时，如果惩罚项扩大了取值范围，这个差值所占的比例才会变小，导致我们只能清晰地区分满足约束的状态和不满足约束的状态，但是不能清晰地区分两种满足约束的状态谁优谁劣。**另外，给非法方案乘上一个相位并不会直接将其测量概率置 0. 还需要后续混合以及经典优化器对参数的调整。

------

#### **Cyclic Hamiltonian-based QAOA**

对于 $x_1+x_2+x_3=1$，在相邻两位之间交换 10 和 01 就能保持 1 的个数。对应的一项可以写成 $(X_iX_j+Y_iY_j)/2$，它交换这两个状态，并把 00 和 11 映到零向量。论文式 (2) 写的是 $X_iX_j+Y_iY_j$，这里除以 2 使交换系数为 1，相应的常数可以吸收到旋转角中。代码还把首尾两位接起来，沿环依次作这样的交换。

这种直接构造适用于互不重叠、各组内非零系数相同的求和约束，即形如 $\sum\limits_i x_{i} = c$ 的约束。但是对于其他形式的约束则还是需要通过惩罚项来加以限制。第 1.3 节的行和、列和共享变量，代码按输入顺序先保证每行恰好有一个 1，再对列和加罚。图着色时同样能保证每个顶点只选一种颜色，相邻顶点是否同色仍要靠惩罚项处理。

要弄清楚 Choco-Q 怎样根据约束决定哪些 bit 一起翻转，先看一层 QAOA 中的两段演化分别做了什么。

------

#### **从矩阵指数看 QAOA 的一层** { #q-matrix-exponential }

论文式 (7) 中，一层 QAOA 写成 $e^{-i\beta H^d}e^{-i\gamma H^o}$，先执行右边的目标演化，再执行左边的驱动演化。刚开始读的时候，我有两个疑问。为什么矩阵可以放在 $e$ 的指数上？同样是矩阵指数，为什么一个只改变相位，另一个可以改变测量概率？我尝试把这两项分别展开了一下。

对于实数 $t$，有 $e^t=\sum\limits_{r=0}^{\infty}t^r/r!$. 把同样的幂级数用在方阵 $A$ 上，规定 $A^0=I$，就得到了矩阵指数的定义（注意，这只是一种推广的定义，并不是由现有的线性代数知识推导出来的），

$$
e^A=\sum_{r=0}^{\infty}\frac{A^r}{r!}
=I+A+\frac{A^2}{2!}+\frac{A^3}{3!}+\cdots.
$$

其中 $A^2$ 是矩阵乘法 $AA$. 例如 $A=\left(\begin{smallmatrix}0&1\\0&0\end{smallmatrix}\right)$ 满足 $A^2=0$，因而 $e^A=I+A$. 对于任意有限维方阵，$\|A^r\|_2\le\|A\|_2^r$，所以各项范数之和不超过 $e^{\|A\|_2}$，这个级数总是收敛。

-----

#### **Objective Hamiltonian** { #q-objective-hamiltonian }

先看一个二值变量 $x_i$. Pauli $Z=\operatorname{diag}(1,-1)$ 满足 $Z\ket{0}=\ket{0}$ 和 $Z\ket{1}=-\ket{1}$，合在一起就有 $Z\ket{x_i}=(1-2x_i)\ket{x_i}$. 把它放在第 $i$ 个 qubit，其余位置放单位矩阵，记为 $Z_i$. 论文中的 $I_i$ 在其余位置也要补齐单位矩阵，所以下面统一写为 $I$.

$$
\begin{aligned}
I_i&=I_2^{\otimes n}=I,\\
Z_i&=I_2^{\otimes(i-1)}\otimes Z\otimes I_2^{\otimes(n-i)},\\
Z_i\ket{x}&=(1-2x_i)\ket{x},\\
\hat x_i\ket{x}&=\frac{I-Z_i}{2}\ket{x}=x_i\ket{x}.
\end{aligned}
$$

将目标函数 $f$ 中的 $x_i$ 换成 $\hat x_i$，就得到 $H^o=f(\hat x_1,\ldots,\hat x_n)$. 由 $H^o\ket{x}=f(x)\ket{x}$，再作用一次有 $(H^o)^2\ket{x}=f(x)^2\ket{x}$. 将这一步代回展开式，

$$
\begin{aligned}
&e^{-i\gamma H^o}\ket{x}\\
&=\sum_{r=0}^{\infty}\frac{(-i\gamma)^r}{r!}(H^o)^r\ket{x}\\
&=\left(1-i\gamma f(x)+\frac{[-i\gamma f(x)]^2}{2!}+\cdots\right)\ket{x}\\
&=e^{-i\gamma f(x)}\ket{x}.
\end{aligned}
$$

第 1.1 节中，两种供货方案的总费用分别是 37 和 47. 假定它们同时出现在叠加态中，目标演化给这两个分量分别乘上 $e^{-37i\gamma}$ 和 $e^{-47i\gamma}$，后者相对于前者多了一个因子 $e^{-10i\gamma}$. 由于相位因子的模长都是 1，测到这两种方案的概率都没有改变。因此，单做这一步演化不够。

前面提到的 Penalty-based QAOA 构造 $H^p$ 的方法与构造 $H^o$ 一样。对于最小化问题，将惩罚项里的变量也作相同的替换，得到，

$$
H^p=\lambda\sum_j\left(\sum_i C_{ji}\hat x_i-c_jI\right)^2.
$$

此时用 $H^o+H^p$ 作目标演化，方案 $x$ 的相位因子变为 $e^{-i\gamma F(x)}$. 要将相位的差别反映到测量结果上，还要看接下来怎样混合各个分量，也就是 Driver Hamilton 要做的事情。

------

#### **Driver Hamiltonian** { #q-driver-hamiltonian }

考虑最简单的求和约束 $x_1+x_2=1$. 在 $\ket{01},\ket{10}$ 这组有序基下，交换两个方案的矩阵恰好为 $X=\left(\begin{smallmatrix}0&1\\1&0\end{smallmatrix}\right)$. 这里用 $X$ 表示两个可行方案张成的二维子空间内的交换。若只翻转第一个物理 qubit，$\ket{01}$ 就会变成不满足约束的 $\ket{11}$.

交换两次回到原来的方案，即 $X^2=I$. 于是 $X^{2r}=I$，$X^{2r+1}=X$. 将矩阵指数中偶数次和奇数次的项分别放在一起，
{: #driver-expansion }

$$
\begin{aligned}
e^{-i\beta X}
&=I-i\beta X+\frac{(-i\beta X)^2}{2!}+\cdots\\
&=\underbrace{\left(1-\frac{\beta^2}{2!}+\frac{\beta^4}{4!}-\cdots\right)}_{\cos\beta}I -i\underbrace{\left(\beta-\frac{\beta^3}{3!}+\frac{\beta^5}{5!}-\cdots\right)}_{\sin\beta}X\\
&=\cos\beta\,I-i\sin\beta\,X.
\end{aligned}
$$

对 $\ket{01}$ 作用一次就得到，

$$
e^{-i\beta X}\ket{01}
=\cos\beta\,\ket{01}-i\sin\beta\,\ket{10}.
$$

现在测得 $\ket{10}$ 的概率为 $\sin^2\beta$. 单比特 $R_X(\theta)$ 的定义为 $e^{-i\theta X/2}$，所以在这组基下，上式的矩阵恰好等于 $R_X(2\beta)$. 对于 $x_1+\cdots+x_n=k$，依次选取相邻两位，在 01 和 10 之间作这样的混合，1 的个数始终为 $k$. 这就是前面 cyclic mixer 的做法。

再把两个演化接起来。记 $a=01,b=10$，假定输入为 $p\ket{a}+q\ket{b}$，一层之后 $\ket{a}$ 的振幅为，

$$
p'=p\,e^{-i\gamma f(a)}\cos\beta
-iq\,e^{-i\gamma f(b)}\sin\beta.
$$

计算 $|p'|^2$ 时会出现交叉项。原来两个方案各自带的相位，现在共同影响同一个方案的测量概率，这样就对测量结果产生了影响。

这里还有一个和实现有关的细节。Choco-Q 从单个可行的计算基态 $\ket{x^{(0)}}$ 出发，第一层先执行目标演化。此时 $e^{-i\gamma_1 f(x^{(0)})}$ 是整个态共有的相位。**只做一层时，固定 $\beta_1$ 改变 $\gamma_1$，理想测量分布不会变。** 目标函数仍然参与对不同 $\beta_1$ 的评分。到了第二层，输入通常已经是叠加态，$\gamma_2$ 才有机会改变分量间的相对相位。

-----

<br>

### 2.2 约束算符与可行子空间

先只考虑一条约束 $\sum\limits_i a_ix_i=k$. 按论文式 (3)，取 $\hat C=\sum\limits_i a_iZ_i$. 令 $s=\sum\limits_i a_i$，$t=\sum\limits_i a_ix_i$，前者只和系数有关，后者还和当前方案有关。于是，

$$
\begin{aligned}
\hat C\ket{x}
&=\sum_i a_i(1-2x_i)\ket{x}\\
&=\left(\sum_i a_i-2\sum_i a_ix_i\right)\ket{x}\\
&=(s-2t)\ket{x}.
\end{aligned}
$$

这一行很容易看错。两个不同的可行解 $x,y$ 都满足 $t=k$，因此 $\hat C\ket{x}=(s-2k)\ket{x}$，$\hat C\ket{y}=(s-2k)\ket{y}$. **相同的是本征值**，所以可行空间是该约束算符的一个本征子空间，本征值就是 $(s-2k)$.

#### **从一条约束到 m 条约束**

把 $Cx=c$ 中的 $C$ 和 $x$ 按矩阵的写法展开，

$$
C=\begin{pmatrix}
C_{11}&\cdots&C_{1n}\\
\vdots&\ddots&\vdots\\
C_{m1}&\cdots&C_{mn}
\end{pmatrix},\qquad
x=\begin{pmatrix}x_1\\ \vdots\\ x_n\end{pmatrix}.
$$

$C_j$ 是第 $j$ 行，$(Cx)_j=C_jx$ 是这一行与 $x$ 的内积。把上一式中的 $a_i$ 换成 $C_{ji}$，记 $s_j=\sum\limits_i C_{ji}$，有，

$$
\begin{aligned}
\hat C_j&=\sum_i C_{ji}Z_i,\\
\hat C_j\ket{x}&=h_j(x)\ket{x},\\
h_j(x)&=s_j-2(Cx)_j.
\end{aligned}
$$

$\hat C_j$ 是检查第 $j$ 条约束的可观测量。若测得的本征值为 $\lambda_j=s_j-2c_j$，对应的约束值就是 $c_j$. 程序里可以在最后测出 $x$ 后直接计算 $C_jx$，无须在相邻两层之间插入测量。所有约束同时满足，得到的公共本征子空间就是可行子空间，

$$
\mathcal H_{\mathcal F}=\operatorname{span}\{\ket{x}:Cx=c,\ x\in\{0,1\}^n\}.
$$

-----

#### **为什么要对易？** { #q-constraint-preservation }

对两个算符 $A,B$，定义对易子 $[A,B]=AB-BA$. 若 $[A,B]=0$，交换作用顺序后结果相同，称二者对易。假设 $\ket{\psi}\in\mathcal H_{\mathcal F}$，混合操作 $U$ 与每一个 $\hat C_j$ 都对易，则，
{: #constraint-preservation }

$$
\hat C_j(U\ket{\psi})
=U\hat C_j\ket{\psi}
=U(\lambda_j\ket{\psi})
=\lambda_j(U\ket{\psi}).
$$

$U$ 可以改变各个可行解的振幅，改变之后的态仍然在原来的公共本征子空间内，即所有的约束依然都满足。$H^o$ 和 $\hat C_j$ 都是计算基下的对角矩阵，目标演化已经满足这一点，即单纯做目标演化已经可以保证始终在可行空间内做状态转移。接下来只要解决驱动项的构造问题，如果驱动演化也可以满足，那么所有的约束就可以一直满足。
{: #q-feasible-subspace }

-----

<br>

### 2.3 由约束矩阵求翻转方向 { #q-driver-directions }

从可行解 $x$ 走到可行解 $y$，令 $u=y-x$. 由于 $x_i,y_i$ 都是二值变量，$u_i$ 只有 $-1,0,1$ 三种取值。把两个方程相减，

$$
Cu=C(y-x)=c-c=\mathbf 0.
$$

反过来，如果 $Cu=\mathbf 0$，且 $x+u$ 的每一位仍为 0 或 1，则 $C(x+u)=Cx+Cu=c$. 这里 $c$ 可以非零。求解齐次方程得到的是**方案的改变量**，初态仍然要从 $Cx=c$ 的解中选取。

#### **一个方向如何作用在计算基态上？**

论文式 (5) 给了三个矩阵，上标是操作的编号。

$$
\sigma^{+1}=\begin{pmatrix}0&0\\1&0\end{pmatrix},\;
\sigma^0=I_2,\;
\sigma^{-1}=\begin{pmatrix}0&1\\0&0\end{pmatrix}.
$$

将它们分别乘到 $\ket{0}=(1,0)^\mathsf{T}$ 和 $\ket{1}=(0,1)^\mathsf{T}$ 上，有，

$$
\begin{array}{c|ccc}
&\sigma^{+1}&\sigma^0&\sigma^{-1}\\ \hline
\ket{0}&\ket{1}&\ket{0}&\mathbf 0\\
\ket{1}&\mathbf 0&\ket{1}&\ket{0}
\end{array}
$$

例如 $\sigma^{+1}\ket{1}=(0,0)^\mathsf{T}$，这一步翻转失败。这里要把零向量 $\mathbf 0$ 和量子态 $\ket{0}$ 区分开来，前者模长为 0，后者模长为 1，前者表示没有任何量子态，后者表示只有 $\ket{0}$ 这个态。将 $n$ 个位置的矩阵作张量积，得到单向转移算符，
{: #direction-action }

$$
\begin{aligned}
T_u&=\sigma^{u_1}\otimes\cdots\otimes\sigma^{u_n},\\
T_u\ket{x}&=\bigotimes_{i=1}^n\big(\sigma^{u_i}\ket{x_i}\big) =\begin{cases}
\ket{x+u},&x+u\in\{0,1\}^n,\\
\mathbf 0,&\text{otherwise}.
\end{cases}
\end{aligned}
$$

这里是逐坐标加法，没有进位。只要一个位置上的结果为零向量，整个张量积就为零向量，比如 $-1-1$ 以及 $+1+1$ 均会失败。

-----

#### **翻转方向与约束算符的对易关系**

分两种情况来算 $[\hat C_j,T_u]\ket{x}$. 

**若转移成功**，先做转移再检查约束，读到的是 $h_j(x+u)$. 先检查再转移，读到的仍是原来的 $h_j(x)$. 用 2.2 节的记号分别写出这两项，

$$
\begin{aligned}
\hat C_jT_u\ket{x}
&=\hat C_j\ket{x+u} =h_j(x+u)\ket{x+u},\\
T_u\hat C_j\ket{x}
&=T_u\big(h_j(x)\ket{x}\big) =h_j(x)\ket{x+u}.
\end{aligned}
$$

两个式子相减，$s_j$ 恰好抵消，

$$
\begin{aligned}
[\hat C_j,T_u]\ket{x}
&=[h_j(x+u)-h_j(x)]\ket{x+u}\\
&=[-2C_j(x+u)+2C_jx]\ket{x+u}\\
&=-2(Cu)_j\,T_u\ket{x}.
\end{aligned}
$$

**若转移失败**，$\hat C_jT_u\ket{x}=\hat C_j\mathbf 0=\mathbf 0$. 反过来先作用 $\hat C_j$ 也只会多出一个系数，$T_u\hat C_j\ket{x}=h_j(x)T_u\ket{x}=\mathbf 0$. 所以上式对所有计算基态都成立，可以去掉两边的 $\ket{x}$，

$$
[\hat C_j,T_u]=-2(Cu)_jT_u.
$$

**当 $Cu=\mathbf 0$ 时，右边对每一个 $j$ 都为零。$-u$ 也满足同一方程，因而 $T_{-u}$ 同样与所有约束算符对易。**

-----

#### **为什么一个方向还不够？**

首先，Hamiltonian 要满足厄米性。由三个矩阵的定义，$(\sigma^{u_i})^\dagger=\sigma^{-u_i}$，于是 $T_u^\dagger=T_{-u}$. 把一个方向和它的逆向相加，有，

$$
\begin{aligned}
H_c(u)&=T_u+T_{-u}=H_c(u)^\dagger,\\
[\hat C_j,H_c(u)]&=[\hat C_j,T_u]+[\hat C_j,T_{-u}]=0.
\end{aligned}
$$

其次，一个 $H_c(u)$ 只能在指定的位置上翻转。若想把任意两个可行解连起来，也就是具备在可行空间内在任意两个可行状态之间做转移的能力，论文式 (5) 考虑所有满足条件的方向，

$$
\begin{aligned}
\Delta&=\{u\in\{-1,0,1\}^n:Cu=\mathbf 0\},\\
H^d&=\sum_{u\in\Delta}H_c(u),\\
[\hat C_j,H^d]&=\sum_{u\in\Delta}[\hat C_j,H_c(u)]=0.
\end{aligned}
$$

这个和仍是厄米矩阵。对实数 $\beta$，$U=e^{-i\beta H^d}$ 满足 $U^\dagger U=e^{i\beta H^d}e^{-i\beta H^d}=I$，因而保持态向量的模长，是一个酉矩阵。

具体来看，如果想证明这个 mixer 具有完备性，可以这么想，对任意两个不同的可行解 $x,y$，取 $u=y-x$（这个减法不做借位，每一位独立做减法，结果取 $-1/0/+1$），则 $u,-u\in\Delta$，并且，

$$
\begin{aligned}
T_u\ket{x}&=\ket{x+y-x}=\ket{y},\\
T_{-u}\ket{y}&=\ket{y+x-y}=\ket{x}.
\end{aligned}
$$

因此保留全部方向时，任意两个可行解之间都有且仅有一条直接相连的边，还要注意不能重复。$\forall u \in \Delta$，$H_c(u)=H_c(-u)$，只保留一个即可，若直接在 Hamiltonian 里把两项都加进去，系数也会加倍。所以实际选取的方向集合记为 $D\subseteq\Delta$. 代码只取一组基础解，驱动项相应改为 $\sum\limits_{u\in D}H_c(u)$.

-----

<br>

### 2.4 哪些局部算符可以交换顺序

上节证明了 $[\hat C_j,H_c(u)]=0$ 和 $[\hat C_j,H_c(v)]=0$. 我读到这里想到一个问题，两个局部项都和同一个约束算符对易，它们互相之间也一定对易吗？

这个问题可以直接根据 $u,v$ 的取值来判断，这很显然，因为 $T_u$ 是 $u$ 唯一定义的。下面两棵树是我在读论文时分别对 $T_u$ 和 $H_c(u)$ 作的推导。这里比较两个算符在整个 $n$ 比特寄存器上的作用。如果只检查某个特定的可行子空间，结论还可能随子空间改变。

#### **单向转移** { #q-one-way-commutation }

先记 $S_+=\sigma^{+1}=\ket{1}\bra{0}$，$S_-=\sigma^{-1}=\ket{0}\bra{1}$. 将这两个矩阵相乘，有，

$$
\begin{aligned}
S_+^2&=S_-^2=0,\\
S_+S_-&=\ket{1}\bra{1},\\
S_-S_+&=\ket{0}\bra{0}.
\end{aligned}
$$

再由张量积的乘法规则，$T_uT_v=\bigotimes_i(\sigma^{u_i}\sigma^{v_i})$. 所以只要逐位检查 $u_i v_i$. 若乘积为 $1$，二者在该位同向翻转。乘积为 $-1$ 表示反向翻转。乘积为 0 就说明至少有一个方向不动这一位。总结之后，我认为可以按下面的顺序判断：

<figure markdown id="fig-tree-unidir">
  ![单向转移的对易判定树。有同向位时对易，否则有反向位时不对易，两种位置都没有时对易](graph_related/note3_transfer_tree.svg){ width="490" }
  <figcaption>图 3　单向转移的对易判定</figcaption>
</figure>

**(i) 至少一位同向 -> 对易。** 在这一位上，两种顺序都会出现 $S_+^2$ 或 $S_-^2$，所以无论作用之前该 bit 是 $\ket{0}$ 还是 $\ket{1}$，作用完之后一定为“转移失败”，所以 $T_uT_v=T_vT_u=0$. 即使其他位上还存在反向翻转，结论也不会改变。

**(ii) 没有同向位，至少一位反向 -> 不对易。** 例如某一位上 $u_i=1,v_i=-1$. 若令 $x_i=1$，则 $S_+S_-\ket{1}=\ket{1}$，而 $S_-S_+\ket{1}=\mathbf 0$. 当 $u_i=-1,v_i=1$ 时就取 $x_i=0$. 对其余反向位也按此规则取值，只有一次翻转的位置选取能完成该次翻转的输入，两边都不动的位置任取。这样拼出一个完整的 $\ket{x}$，使得不对易，

$$
T_uT_v\ket{x}\ne\mathbf 0,\qquad T_vT_u\ket{x}=\mathbf 0.
$$

**(iii) 既无同向位，也无反向位 -> 对易。** 每一位至少有一个因子为 $I_2$，所有局部乘积都可以交换顺序，整个张量积也可以。

三个分支互斥且完备，图 3 中只有 (ii) 不对易，以上是对单向转移算符的分析。

注意到，对于非零的 $u$，任选一位 $u_i\ne0$，$T_u$ 和 $T_{-u}$ 对输入 $x_i$ 的要求恰好相反。因此，对于一个计算基态 $\ket{x}$，$H_c(u)\ket{x}$ 只可能是一个计算基态或零向量，即 $T_u\ket{x}$ 与 $T_{-u}\ket{x}$ 不可能同时成功转移。那么我们接着分析双向转移算符 $H_c(u)$ 和 $H_c(v)$ 的对易性。

-----

#### **双向转移** { #q-local-commutation }

现在把 $T_u$ 换成 $H_c(u)=T_u+T_{-u}$，把 $T_v$ 换成 $H_c(v)=T_v+T_{-v}$. 原来一个乘积变成了四个。分别记为四条路径，

$$
\begin{array}{ll}
P_1=T_uT_v,&P_2=T_uT_{-v},\\
P_3=T_{-u}T_v,&P_4=T_{-u}T_{-v}.
\end{array}
$$

于是 $H_c(u)H_c(v)=\sum\limits_{\ell=1}^4P_\ell$. 记 $S_u=\{i:u_i\ne0\}$，$S_v=\{i:v_i\ne0\}$，二者共同翻转的位置组成 $S=S_u\cap S_v$. 若 $S_u\ne S_v$，就至少有一位只被其中一个方向翻转。

<figure markdown id="fig-tree-bidir">
  ![双向转移的对易判定树及四项乘积。第 2、3 项的蓝线旁标注原方向同向，第 1、4 项的橙线旁标注原方向反向](graph_related/note4_hamiltonian_tree.svg){ width="840" }
  <figcaption>图 4　(a) 双向转移的对易判定。(b) 四项乘积，连线旁标出共同翻转位上的条件。每项先作用右端算符。</figcaption>
</figure>

为什么图 4(b) 中的两条交叉线要归为一组？只取一个共同翻转位 $i$，令 $a=u_i,b=v_i$. 把四条路径在该位上的两次改变量相加，依次得到，

$$
\begin{array}{c|rrrr}
 &P_1&P_2&P_3&P_4\\ \hline
\text{sum}&a+b&a-b&b-a&-a-b\\
a=b&2a&0&0&-2a\\
a=-b&0&2a&-2a&0
\end{array}
$$

一个 bit 连续加 2 或减 2 一定失败。因此，同向翻转的位只允许路径 &#9313;、&#9314;，反向翻转的位只允许路径 &#9312;、&#9315;. 这里的“允许”只说明该位置没有把这条路径排除，输入的取值和其他位置还需要继续检查。

**(i) 没有共同翻转位 -> 对易。** 一个方向要翻转的位，另一个方向在该位上的作用都是单位矩阵，因而四项均可逐项交换顺序。

**(ii) 共同位中既有同向又有反向 -> 对易。** 同向位排除了 &#9312;、&#9315;，反向位又排除了 &#9313;、&#9314;. 四个乘积全为零，反过来执行也一样。

**(iii) 共同位全同向或全反向，且两边翻转的位置相同 -> 对易。** 此时 $v=u$ 或 $v=-u$，有 $H_c(u)=H_c(v)$，这时自然是对易的。从路径上也可以看出来，用 $P_\ell'$ 表示把 $P_\ell$ 中两个算符的顺序颠倒，例如 $P_2'=T_{-v}T_u$. 去掉为零的路径，剩下的项可以一一配对，

$$
\begin{array}{c|ll}
v=u &P_2=P_3'&P_3=P_2'\\
v=-u&P_1=P_4'&P_4=P_1'
\end{array}
$$

所以即使单独看某一条路径时不能交换顺序，四项之和仍然相同。

**(iv) 共同位全同向或全反向，另有只被一个方向翻转的位 -> 不对易。** 怎样找到一个基态，使得交换顺序以后结果不同？不妨交换 $u,v$ 的名称，使得至少有一位只被 $u$ 翻转。共同位全同向时令 $w=v$，全反向时令 $w=-v$. 这样 $H_c(w)=H_c(v)$，而且在所有共同位上都有 $w_i=u_i$.

先安排 $u$ 翻转成功，再安排 $-w$ 翻转成功。按照每一位的要求选取输入，

$$
x_i=\begin{cases}
(1-u_i)/2,& i\in S_u,\\
(1+w_i)/2,& i\in S_v\setminus S_u,\\
0,& i\notin S_u\cup S_v.
\end{cases}
$$

第一行保证 $T_u\ket{x}=\ket{x+u}$. 共同位经 $u$ 翻转后，恰好满足 $-w$ 的输入要求。只被 $w$ 翻转的位，第二行已经提前安排好了。因此，

$$
\begin{aligned}
H_c(v)H_c(u)\ket{x}
&=T_{-w}T_u\ket{x}\\
&=\ket{x+u-w}\ne\mathbf 0.
\end{aligned}
$$

若共同位全同向，上式走的是 $P_2'$. 若全反向，走的就是 $P_1'$. 反过来先作用 $H_c(v)$，$T_{-w}$ 在共同位上立即失败，只剩 $T_w$ 可能成功。即使 $T_w$ 成功，也有两个问题：

- 共同位刚沿 $w$ 翻转过一次，$u$ 又要沿同一方向翻转，故 $T_u$ 失败；
- 只被 $u$ 翻转的那一位还保持原值 $(1-u_{i})/2$，因此 $T_{-u}$ 也失败。

于是 $H_c(u)H_c(v)\ket{x}=\mathbf 0$，和先前的结果不同。这就证明了分支 (iv) 中的两个局部 Hamiltonian 不对易。

归纳起来，$H_c(u)$ 和 $H_c(v)$ **不对易当且仅当**下面三个条件同时成立：

1. 至少有一个共同翻转位。
2. 在共同翻转位上，要么全部同向，要么全部反向。
3. 至少有一位只被其中一个方向翻转。

用程序实现时，从头到尾扫描一遍 $u,v$，分别记录是否见过同向位、反向位和单独翻转位即可。整个判定只需 $O(n)$ 时间，不必生成两个 $2^n\times2^n$ 的矩阵。

关于局部转移算符对易性的分析如上，这是我自己想分析一下的问题，与 Choco-Q 文章的 Design 的紧密度倒是不高。

-----

<br>

### 2.5 Serialization 保留了什么

驱动哈密顿量包含多个局部项。直接把它们的整体演化分解成基本门，电路往往很深。每个局部项只涉及一组待翻转的 bit，可以单独实现。Choco-Q 因此按固定顺序逐个执行局部演化，这就是串行化。以论文式 (6) 的两个驱动项 $A,B$ 为例，整体演化为 $e^{-i\beta(A+B)}$. 串行化后先执行 $e^{-i\beta A}$，再执行 $e^{-i\beta B}$. 下面用这个例子看分步之后解是否仍然可行，以及测量概率会怎样变化。

$$
\begin{aligned}
x_1-x_3&=0,\quad x_1+x_2+x_4=1,\\
u_1&=(-1,1,-1,0)^\mathsf{T},\\
u_2&=(0,-1,0,1)^\mathsf{T}.
\end{aligned}
$$

令 $A=H_c(u_1)$、$B=H_c(u_2)$. $A$ 交换 $\ket{1010}$ 和 $\ket{0100}$，$B$ 交换 $\ket{0100}$ 和 $\ket{0001}$. 三个状态都满足约束，两条边接在一起，就能看出为什么顺序有影响。从 $\ket{1010}$ 出发，先做 $A$，得到 $\ket{0100}$，然后就能做 $B$. 如果先做 $B$，它要交换的第 2、4 位此时都是 0，两个翻转方向都无法作用，结果是零向量。所以，

$$
BA\ket{1010}=\ket{0001},\qquad
AB\ket{1010}=\mathbf 0.
$$

同一个输入得到了两个结果，因此 $[A,B]\ne0$. 接着看 $AB$ 和 $BA$ 的差别怎样进入演化算符。

令 $s=-i\beta$，按上面的顺序先做 $A$、再做 $B$，两段演化的乘积为 $e^{sB}e^{sA}$. 将它与整体演化 $e^{s(A+B)}$ 比较，先展开后者，
{: #joint-taylor-expansion }

$$
\begin{aligned}
&(A+B)^2=A^2+AB+BA+B^2,\\
&e^{s(A+B)}=I+s(A+B)+\frac{s^2}{2}(A^2+AB+BA+B^2)+O(s^3).
\end{aligned}
$$

再把两个指数分别展开，

$$
\begin{aligned}
e^{sA}&=I+sA+\frac{s^2}{2}A^2+O(s^3),\\
e^{sB}&=I+sB+\frac{s^2}{2}B^2+O(s^3).
\end{aligned}
$$

按先 $A$ 后 $B$ 的顺序相乘，二阶交叉项为 $(sB)(sA)=s^2BA$. 因此，
{: #serial-taylor-expansion }

$$
\begin{aligned}
e^{sB}e^{sA}&=I+s(A+B)+\frac{s^2}{2}(A^2+2BA+B^2)+O(s^3),\\
e^{sB}e^{sA}-e^{s(A+B)}&=\frac{s^2}{2}(BA-AB)+O(s^3).
\end{aligned}
$$

若 $[A,B]=0$，二项式定理保证两个表达式对任意 $s$ 都相等。若 $[A,B]\ne0$，两者在一次整步演化中从二阶开始出现差别。把总角度分成更小的段，每段的二阶误差就会随角度的平方缩小，这就是 Trotter Decomposition 的思路。

----

#### **Trotter decomposition**

一阶 Trotter 分解把总演化切成 $r$ 个相同的短步，再在每一步里按先 $A$ 后 $B$ 的顺序近似。小步的误差会变小，重复 $r$ 次又会累积误差。为算清总误差，先把整体演化精确地写成 $r$ 段，每段的角度为 $\beta/r$.

$$
e^{-i\beta(A+B)}
=\left(e^{-i\beta(A+B)/r}\right)^r=V^r.
$$

接下来才引入近似。沿用先 $A$ 后 $B$ 的顺序，用 $W=e^{-i\beta B/r}e^{-i\beta A/r}$ 代替 $V$. 将 $s=-i\beta/r$ 代入，单步误差为 $O(\beta^2/r^2)$. 利用 $V,W$ 都是酉矩阵，算符 2-范数为 1，有

$$
\begin{aligned}
W^r-V^r
&=\sum_{j=0}^{r-1}W^{r-1-j}(W-V)V^j,\\
\|W^r-V^r\|_2&\le r\|W-V\|_2=O(\beta^2/r).
\end{aligned}
$$

固定 $A,B,\beta$ 时，步数增加到两倍时，每一步的主要误差约为原来的四分之一，累积误差的上界约为原来的一半，不过执行时间可能会上升。

------

#### **Choco-Q 的处理** { #q-serialization }

Trotter 分解反复执行短步，是为了逼近整体演化。但是 Choco-Q 在每层里按固定顺序把各个局部项执行一次，不是证明串行化局部演化之后的结果与原演化是完全相同的，而是证明串行化局部演化之后可以保证始终处于可行空间内。论文 Lemma 1 证明这种做法仍能保持可行空间，因为每个局部演化都保持各条约束。

由 $[\hat C_j,H_c(u)]=0$，可以把 $\hat C_j$ 依次移过 $H_c(u)$ 的每一个因子，故 $\hat C_j$ 与每次幂、整个指数都对易。将实际选取的方向依次记为 $u_1,\ldots,u_d$，令 $U_t=e^{-i\beta H_c(u_t)}$. 串行演化为 $U_s=U_d\cdots U_1$，则，

$$
\begin{aligned}
\hat C_j U_s
&=U_d\hat C_j U_{d-1}\cdots U_1\\
&=\cdots=U_d\cdots U_1\hat C_j=U_s\hat C_j.
\end{aligned}
$$

整个推导只移动了 $\hat C_j$，没有交换任意两个局部演化的顺序。令 $U_c=e^{-i\beta\sum_{t=1}^dH_c(u_t)}$，从同一个可行解 $\ket{x}$ 出发，记 $\ket{x_c}=U_c\ket{x}$，$\ket{x_s}=U_s\ket{x}$. 这里可直接把本征方程算出来。整体演化 $U_c$ 与 $\hat C_j$ 对易，因为生成它的每个局部项都与同一个 $\hat C_j$ 对易，它们的和也与 $\hat C_j$ 对易。用 $\ell=c,s$ 分别表示整体演化和串行演化，有，

$$
\hat C_j\ket{x_\ell}
=U_\ell\hat C_j\ket{x} =\lambda_j\ket{x_\ell}.
$$

由 2.2 节，两者都属于本征值为 $\lambda_j$ 的子空间。记 $U=U_s$，即 $\ket{x_s}=U\ket{x}$. 则串行演化后的约束期望值如下，
{: #serial-constraint-expectation }

$$
\begin{aligned}
\bra{x_s}\hat C_j\ket{x_s}
&=\bra{Ux}\hat C_j\ket{Ux} =\bra{x}U^\dagger\hat C_jU\ket{x}=\bra{x}\hat C_j\ket{x}\\
&=\lambda_j=\bra{x_c}\hat C_j\ket{x_c}.
\end{aligned}
$$

其中 $U^\dagger\hat C_jU=\hat C_j$，因为 $U$ 与 $\hat C_j$ 对易，并且 $U^\dagger U=I$. 上面的本征方程表明，输出中每个振幅非零的方案 $y$ 都满足 $h_j(y)=\lambda_j$，即 $C_jy=c_j$. 这里能保证每次理想测量都满足约束，所以串行化局部演化也可以始终满足全部约束条件。

比如，取 $\beta=\pi/4$，初态为 $\ket{1010}$. 

**先执行 $u_1$ 对应的演化，再执行 $u_2$ 对应的演化**，得到，
{: #serial-state-expansion }

$$
U_s\ket{1010}
=\cos\beta\,\ket{1010} -i\sin\beta\cos\beta\,\ket{0100} -\sin^2\beta\,\ket{0001}.
$$

这三项可以按两步算。第一次演化产生 $\cos\beta\,\ket{1010}-i\sin\beta\,\ket{0100}$. 第二次演化保留 $\ket{1010}$，并把 $\ket{0100}$ 分成保留原位和转到 $\ket{0001}$ 的两个分量。因此 $\ket{0001}$ 的振幅是两次转移系数 $-i\sin\beta$ 的乘积。

同理，**先执行 $u_2$ 对应的演化，再执行 $u_1$ 对应的演化**，得到，

$$
U_s'\ket{1010}
=\cos\beta\,\ket{1010}-i\sin\beta\,\ket{0100}.
$$

整体演化也可以手算。按 $\ket{1010}$、$\ket{0100}$、$\ket{0001}$ 的顺序排列可行基态，$A$ 交换前两个，$B$ 交换后两个。在这三个基态上，$A+B$ 的矩阵为，

$$
M=\begin{pmatrix}0&1&0\\1&0&1\\0&1&0\end{pmatrix},
\qquad
M^2=\begin{pmatrix}1&0&1\\0&2&0\\1&0&1\end{pmatrix}.
$$

再乘一次得到 $M^3=2M$，所以 $M^4=2M^2$、$M^5=4M$. 依此类推，对 $r\geq 0$，有 $M^{2r+1}=2^rM$ 和 $M^{2r+2}=2^rM^2$. 仿照 2.1 节，将泰勒级数中的奇数次幂和正偶数次幂分别合并。
{: #joint-matrix-series }

$$
\begin{aligned}
e^{-i\beta M}
&=I-i\beta M-\frac{\beta^2}{2!}M^2
  +i\frac{\beta^3}{3!}M^3+\frac{\beta^4}{4!}M^4+\cdots\\
&=I-i\left(\beta-\frac{2\beta^3}{3!}+\frac{4\beta^5}{5!}-\cdots\right)M\\
&\quad+\left(-\frac{\beta^2}{2!}+\frac{2\beta^4}{4!}-\frac{4\beta^6}{6!}+\cdots\right)M^2.
\end{aligned}
$$

令 $\alpha=\sqrt{2}\beta$. 第一个括号内的级数等于 $\frac{1}{\sqrt{2}}\sin\alpha$，第二个括号内的级数等于 $\frac{1}{2}(\cos\alpha-1)$. 因此，

$$
e^{-i\beta M}=I-i\frac{\sin\alpha}{\sqrt2}M
+\frac{\cos\alpha-1}{2}M^2.
$$

将 $I$、$M$ 和 $M^2$ 代入上式，得到完整的演化矩阵，
{: #joint-matrix-entries }

$$
e^{-i\beta M}=
\begin{pmatrix}
\dfrac{1+\cos\alpha}{2} & -i\dfrac{\sin\alpha}{\sqrt{2}} & \dfrac{\cos\alpha-1}{2}\\[5pt]
-i\dfrac{\sin\alpha}{\sqrt{2}} & \cos\alpha & -i\dfrac{\sin\alpha}{\sqrt{2}}\\[5pt]
\dfrac{\cos\alpha-1}{2} & -i\dfrac{\sin\alpha}{\sqrt{2}} & \dfrac{1+\cos\alpha}{2}
\end{pmatrix}.
$$

$\ket{1010}$ 是刚才选定的第一个基态，其坐标为 $(1,0,0)^\mathsf{T}$，所以矩阵乘这个向量就取出第一列，
{: #joint-matrix-state }

$$
\begin{aligned}
e^{-i\beta M}\ket{1010}
&=\frac{1+\cos\alpha}{2}\ket{1010}
-i\frac{\sin\alpha}{\sqrt{2}}\ket{0100}+\frac{\cos\alpha-1}{2}\ket{0001}.
\end{aligned}
$$

将三个振幅分别取模平方，就能和串行演化的测量概率比较。例如测到 $\ket{0001}$ 的概率为 $\left(\frac{\cos\alpha-1}{2}\right)^2$. 代入 $\beta=\pi/4$，约为 7.73%.

| 演化顺序 | $\ket{1010}$ | $\ket{0100}$ | $\ket{0001}$ | 可行率 |
| :--- | ---: | ---: | ---: | ---: |
| 整体演化 | 52.13% | 40.14% | 7.73% | 100% |
| 先 $u_1$ 再 $u_2$ | 50% | 25% | 25% | 100% |
| 先 $u_2$ 再 $u_1$ | 50% | 50% | 0% | 100% |

三种演化的可行率都是 100%. 同一个可行解 $\ket{0001}$ 的测量概率却随实施方式而变。 论文 Fig. 4 中的 4000 和 24 比较的是所示实现的电路深度。前者 Trotter  Decomposition 采用 $100\times40$ 的重复结构，后者 Choco-Q 依次执行深度为 14 和 10 的两个局部演化，串行化可以显著降低电路深度。

<figure markdown id="fig-layer">
  ![从 1010 出发，先执行目标演化，再依次执行两个局部驱动演化](graph_related/circuit_chocoq_ansatz.svg){ width="650" }
  <figcaption>图 5　一层 Choco-Q</figcaption>
</figure>

-----

<br>

### 2.6 一个局部 Hamiltonian 如何分解成基本门 { #q-local-decomposition }

#### **翻转位上的像空间和零空间**

设 $u\ne\mathbf 0$，记 $S=\{i:u_i\ne0\}$，其中共有 $k$ 个位置。先按原顺序取出这 $k$ 个翻转位，记 $H_S$ 为 $H_c(u)$ 在这些位上的局部算符。其余 $n-k$ 位在 $T_u$ 和 $T_{-u}$ 中的因子都是 $I_2$，这次演化保持它们的取值。论文式 (12) 中的 $v_i,\bar v_i$ 只在 $i\in S$ 时取到二值，因此只用它们来构造翻转位上的基态。

对于 $u_i=+1$，输入只能是 0，输出为 1. 对于 $u_i=-1$，输入只能是 1，输出为 0. 把每个位置上唯一允许的输入和输出拼起来，记为 $a=\bar v_1\cdots\bar v_k$ 和 $b=v_1\cdots v_k$，其中，

$$
\bar v_i=\frac{1-u_i}{2},\qquad v_i=\frac{1+u_i}{2}.
$$

因此，在这 $k$ 位上，$T_u$ 的作用是把 $\ket{a}$ 送到 $\ket{b}$，$T_{-u}$ 则把 $\ket{b}$ 送回 $\ket{a}$，对于与 $\ket{a}$ 与 $\ket{b}$ 正交的基态则直接映射到 0，则该算符 $H_S$ 为，

$$
H_S =\ket{b}\bra{a}+\ket{a}\bra{b}.
$$

从这两行可以直接读出两个正交子空间：

- **像空间** $W=\operatorname{span}\{\ket{a},\ket{b}\}$，维数为 2，$H_S$ 在 $W$ 上交换这两个基态。
- **零空间** $W^\perp$，维数为 $2^k-2$. 其余 $2^k-2$ 个计算基态都与 $\ket{a},\ket{b}$ 正交，构成 $W^\perp$ 的一组基。$H_S$ 将这些基态全部送到零向量。特别地，$k=1$ 时零空间的维数为 0.

------

#### **本征子空间的维数与演化相位** { #q-local-eigenspaces }

在二维的 $W$ 内，把两个基态相加和相减。交换两个加数时，和保持原样，差变号。归一化后得到两个正交的本征态，

$$
\begin{aligned}
\ket{x^\pm}&=\frac{\ket{b}\pm\ket{a}}{\sqrt2},\\
H_S\ket{x^\pm}
&=\frac{\ket{a}\pm\ket{b}}{\sqrt2}
=\pm\ket{x^\pm}.
\end{aligned}
$$

所以翻转位的空间分成三个正交的本征子空间，再把其余 $n-k$ 位放回去（这些是自由的量子比特）。将翻转位和其余位分组书写时，$H_c(u)=H_S\otimes I_{2^{n-k}}$. 对其余位的每个计算基态 $\ket{z}$，原来的本征向量 $\ket{\phi}$ 都给出一个本征值相同的 $\ket{\phi}\otimes\ket{z}$. 因此，放回这些位后，每个本征子空间的维数都乘以 $2^{n-k}$.

| 本征值 $\lambda$ | 翻转位上的本征子空间 | $k$ 位维数 | $n$ 位维数 | 相位 $e^{-i\beta\lambda}$ |
| :---: | :--- | :---: | :---: | :---: |
| $+1$ | $\operatorname{span}\{\ket{x^+}\}$ | $1$ | $2^{n-k}$ | $e^{-i\beta}$ |
| $-1$ | $\operatorname{span}\{\ket{x^-}\}$ | $1$ | $2^{n-k}$ | $e^{i\beta}$ |
| $0$ | $W^\perp$ | $2^k-2$ | $(2^k-2)\cdot 2^{n-k}$ | $1$ |

两列维数分别加起来是 $2^k$ 和 $2^n$. 论文式 (11) 中的 $\ket{\mathrm{other}}$ 就是零本征子空间中的态，演化相位为 1. 其余两个本征子空间的直和是像空间，所以像空间在翻转位上是二维，放回其余位后是 $2^{n-k+1}$ 维，符合线性代数的线性空间维数的规律。

比如 $u_1=(-1,1,-1,0)^\mathsf{T}$，$n=4$、$k=3$，翻转位上的两个串是 $a=101$ 和 $b=010$. 第四位取 0 或 1 时，各有一对计算基态参与交换，分别是 $\ket{1010}$ 与 $\ket{0100}$，以及 $\ket{1011}$ 与 $\ket{0101}$. 按 $+1,-1,0$ 的顺序，本征子空间的维数从 $(1,1,6)$ 变为 $(2,2,12)$，基本上是这么理解的。

-----

#### **从谱分解到相位门** { #q-spectral-phase-gate }

记 $P_\pm=\ket{x^\pm}\bra{x^\pm}$，它们分别投影到本征值为 $+1$ 和 $-1$ 的子空间。零本征子空间的投影是 $P_0=I-P_+-P_-$，所以，

$$
\begin{aligned}
H_S &= P_+-P_-,\\
e^{-i\beta H_S} &= e^{-i\beta}P_++e^{i\beta}P_-+P_0.
\end{aligned}
$$

第一行来自本征值 $+1,-1,0$，第二行把这三个本征值分别代入指数。这个表达式给出了需要施加的相位。要用电路实现它，可以先用一个酉变换 $G$ 将 $\ket{x^+}$ 和 $\ket{x^-}$ 送到两个容易用受控门选中的计算基态，

$$
\begin{aligned}
G\ket{x^+}&=\ket{s_+}=\ket{0}\ket{1}^{\otimes(k-1)},\\
G\ket{x^-}&=\ket{s_-}=\ket{1}^{\otimes k}.
\end{aligned}
$$

这两个目标态的后 $k-1$ 位都为 1，首位区分正负本征值。因为 $G$ 保持内积，零本征子空间会被送到与这两个目标态都正交的子空间。换到计算基后，哈密顿量和演化算符分别是，

$$
\begin{aligned}
D_H &= GH_SG^\dagger=\ket{s_+}\bra{s_+}-\ket{s_-}\bra{s_-},\\
D(\beta) &= e^{-i\beta D_H},\\
e^{-i\beta H_S} &= G^\dagger D(\beta)G.
\end{aligned}
$$

$D(\beta)$ 给 $\ket{s_+}$ 和 $\ket{s_-}$ 分别乘上 $e^{-i\beta}$ 和 $e^{i\beta}$，其余计算基态的相位因子都是 1. 论文式 (15) 的多控相位门 $P(\theta)$ 只给全 1 的基态 $\ket{s_-}$ 加相位。在 $k$ 个翻转位上将它记为 $P_k(\theta)$，并令 $Q_\pm=\ket{s_\pm}\bra{s_\pm}$. 首位的 $X_1$ 交换 $\ket{s_+}$ 与 $\ket{s_-}$，所以

$$
\begin{aligned}
P_k(\beta)&=I+(e^{i\beta}-1)Q_-,\\
X_1P_k(-\beta)X_1&=I+(e^{-i\beta}-1)Q_+.
\end{aligned}
$$

第一行给首位为 1 的目标态加相位。第二行先翻转首位，让首位为 0 的目标态也能触发相位门，再翻回去。由于 $Q_-Q_+=0$，把两行相乘，正好得到 $D(\beta)$. 代回换基公式，就是论文式 (13) 的电路分解，

$$
e^{-i\beta H_S}
=G^\dagger \underbrace{P_k(\beta)X_1P_k(-\beta)X_1}_{D(\beta)} G.
$$

从右往左执行，先做 $G$，再施加中间四个门，最后用 $G^\dagger$ 回到原基。完整的 $e^{-i\beta H_c(u)}$ 在其余 $n-k$ 位上作用为单位算符。上面的这个就是论文中对局部演化的分解结果，只不过论文中直接给出这个式子，似乎是“从天而降”的，这里想分析的是，这一个分解其实是从 $H_c(u)$ 的线性代数性质出发，沿着零空间/像空间、到给不同本征空间的态加相位一步一步推导过来，有逻辑可循。

------

#### **转换门 G**

<figure markdown id="fig-algorithm-g">
  ![Choco-Q 的 Algorithm 1. 从末位向首位施加 CX 并按输入方向补 X，最后对首位施加 Hadamard 门](graph_related/chocoq_algorithm_1.svg){ width="460" }
  <figcaption>Choco-Q 原文 Algorithm 1（论文第 6 页）</figcaption>
</figure>

上面的分解中，$P_k(\theta)$ 门与 $X_1$ 门很好实现，但是要实现上面定义的 $G$，似乎不那么直接。文章中的算法是先用 CX 和 $X$ 把 $\ket{a}$、$\ket{b}$ 这两条分支的后 $k-1$ 位都变成 1. 两条分支只在首位不同，再用 Hadamard 门把首位的加、减叠加变为 0 和 1.

观察任意相邻两位。将前一位作为控制、后一位作为目标做一次 CX，$v$ 和 $\bar v$ 的两条分支分别得到，
{: #conversion-xor }

$$
\begin{aligned}
q_i(v)&=v_{i-1}\oplus v_i,\\
q_i(\bar v)&=(1-v_{i-1})\oplus(1-v_i)=v_{i-1}\oplus v_i=q_i(v).
\end{aligned}
$$

两位不同，异或结果已经是 1. 两位相同，结果为 0，再对该位补一个 $X$. 论文 Algorithm 1 从 $i=k$ 倒着做到 2，这样每一位在被改写之前已作为下一位的控制使用过。编排电路时就可以根据 $v$ 确定哪些位置需要加 $X$，不需要测量。比如对刚才的 $u_1$，先做 CX(q2, q3)，再做 CX(q1, q2)，有，

| 输入 | 第一次 CX 后 | 第二次 CX 后 |
| :---: | :---: | :---: |
| 010 | 011 | 011 |
| 101 | 101 | 111 |

将上表的两行相加或相减，除以 $\sqrt2$，再对第一位做 Hadamard 门，得到，

$$
\begin{aligned}
\ket{x^\pm}
&\longmapsto \frac{\ket{0}\pm\ket{1}}{\sqrt2}\ket{1\cdots1},\\
G\ket{x^+}&=\ket{0}\ket{1\cdots1},\\
G\ket{x^-}&=\ket{1}\ket{1\cdots1}.
\end{aligned}
$$

本例对应的输出分别是 011 和 111. 整个 $G$ 用到 $(k-1)$ 个 CX，至多 $(k-1)$ 个 $X$ 和一个 Hadamard 门，门数随 $k$ 线性增长。然后执行剩余电路：

<figure markdown id="fig-convert">
  ![前后两组虚线框分别是 G 和逆变换，中间是两个受控相位门](graph_related/circuit_decomposition_flow.svg){ width="700" }
  <figcaption>图 6　方向 (−1, 1, −1, 0) 的局部演化。第四个 qubit 在整个过程中保持不变，略去。</figcaption>
</figure>

------

#### **其余的态会不会误触发相位门？**

酉矩阵满足 $G^\dagger G=GG^\dagger=I$，因此保持内积。若 $\ket{y}$ 与两个本征态都正交，则，
{: #converted-inner-product }

$$
\big(G\ket{x^\pm}\big)^\dagger G\ket{y}
=\bra{x^\pm}G^\dagger G\ket{y}
=\braket{x^\pm|y}=0.
$$

所以 $G\ket{y}$ 在两个目标态 $\ket{s_+}$ 和 $\ket{s_-}$ 上的振幅都为零。首位翻转只会交换这两个位置的振幅，它们仍然为零。两次相位门均不起作用，两个 $X_1$ 相消，最后 $G^\dagger G\ket{y}=\ket{y}$. 这就验证了式 (13) 在零本征子空间上的作用。**这源于酉矩阵保正交的性质，原来属于不同正交本征空间的量子态经过映射后进入的本征空间也是正交的。**

完整寄存器上的电路只在 $k$ 个翻转位上执行这个分解，其余位上张量乘单位算符。这也解释了为什么 $G$ 的构造可以有很多种。只要它是酉矩阵，并将两个指定的本征态分别送到上述两个位置，其余正交向量怎样排列都不影响结果。感觉酉矩阵的性质很好。

-----

<br>

### 2.7 多控相位门的实现

还剩下图 6 中的 $P_k(\beta)$. 对一个 qubit，$P(\theta)=\operatorname{diag}(1,e^{i\theta})$，而

$$
R_Z(\theta)=\begin{pmatrix}
e^{-i\theta/2}&0\\0&e^{i\theta/2}
\end{pmatrix}.
$$

所以 $R_Z$ 对 $\ket{0}$ 也有作用。论文利用的正是第一项，$R_Z(-2\beta)\ket{0}=e^{i\beta}\ket{0}$. 准备一个初态为 $\ket{0}$ 的辅助位，当且仅当所有数据位都是 1 时，在它上面执行这次旋转。辅助位仍为 $\ket{0}$，而数据寄存器中全 1 的那一项就多出了相位 $e^{i\beta}$，也是很巧妙的一个做法。

#### **从一次多控旋转到四次分组控制** { #q-phase-control }

将数据位分为 $A,B$ 两组，分别用 $a,b$ 表示该组是否全为 1. 论文为了画图方便，将两组大小都记为 $n$，所以写成了 $2n$ 个控制位。实际代码把 $k$ 个活动位分成 $\lfloor k/2\rfloor$ 和 $\lceil k/2\rceil$ 两组，总数仍为 $k$.

<figure markdown id="fig-phase">
  ![四个控制位分成两组，交替控制辅助位上的 X 门，四次 RZ 的旋转角正负交替](graph_related/circuit_mcphase_decomp.svg){ width="710" }
  <figcaption>图 7　以四个数据位为例分解多控相位门</figcaption>
</figure>

刚开始看图 7 时，我把门上标的 $\beta/2$ 和手算出来的 $\beta/4$ 混在了一起。前者是旋转角的绝对值，后者是基态振幅得到的相位角的绝对值，要区分。把两种旋转角分别代入 $R_Z(\theta)$，有，

$$
\begin{aligned}
R_Z(-\beta/2)&=\operatorname{diag}(e^{i\beta/4},e^{-i\beta/4}),\\
R_Z(+\beta/2)&=\operatorname{diag}(e^{-i\beta/4},e^{i\beta/4}).
\end{aligned}
$$

逐门计算。$X^a$ 表示 $A$ 组全为 1 时翻转辅助位，$X^b$ 同理。每行对应一种 $(a,b)$ 取值。辅助位初态为 $\ket{0}$，从左往右依次列出图 7 中每个门作用后的状态和累积相位：

<div markdown id="phase-trace">

| $(a,b)$ | $R_Z(-\beta/2)$ | $X^a$ | $R_Z(+\beta/2)$ | $X^b$ | $R_Z(-\beta/2)$ | $X^a$ | $R_Z(+\beta/2)$ | $X^b$ | Final |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $(1,1)$ | $e^{i\beta/4}\ket{0}$ | $e^{i\beta/4}\ket{1}$ | $e^{i\beta/2}\ket{1}$ | $e^{i\beta/2}\ket{0}$ | $e^{3i\beta/4}\ket{0}$ | $e^{3i\beta/4}\ket{1}$ | $e^{i\beta}\ket{1}$ | $e^{i\beta}\ket{0}$ | $e^{i\beta}\ket{0}$ |
| $(0,1)$ | $e^{i\beta/4}\ket{0}$ | $e^{i\beta/4}\ket{0}$ | $\ket{0}$ | $\ket{1}$ | $e^{-i\beta/4}\ket{1}$ | $e^{-i\beta/4}\ket{1}$ | $\ket{1}$ | $\ket{0}$ | $\ket{0}$ |
| $(1,0)$ | $e^{i\beta/4}\ket{0}$ | $e^{i\beta/4}\ket{1}$ | $e^{i\beta/2}\ket{1}$ | $e^{i\beta/2}\ket{1}$ | $e^{i\beta/4}\ket{1}$ | $e^{i\beta/4}\ket{0}$ | $\ket{0}$ | $\ket{0}$ | $\ket{0}$ |
| $(0,0)$ | $e^{i\beta/4}\ket{0}$ | $e^{i\beta/4}\ket{0}$ | $\ket{0}$ | $\ket{0}$ | $e^{i\beta/4}\ket{0}$ | $e^{i\beta/4}\ket{0}$ | $\ket{0}$ | $\ket{0}$ | $\ket{0}$ |

</div>

以 $(1,1)$ 这一行为例。第一次旋转时辅助位为 $\ket{0}$，取第一个矩阵的左上角，得到因子 $e^{i\beta/4}$. 随后 $X^a$ 将辅助位翻成 $\ket{1}$，第二次旋转取第二个矩阵的右下角，乘上的仍然是 $e^{i\beta/4}$. 四次旋转后累积的相位因子为 $(e^{i\beta/4})^4=e^{i\beta}$. 其余三行中，正负相位恰好抵消。

也可以直接把四次旋转前的辅助位写成 $0,a,a\oplus b,b$. 设总相位角为 $\phi$，则

$$
\begin{aligned}
\phi&=\frac{\beta}{4}\big[1-(-1)^a+(-1)^{a\oplus b}-(-1)^b\big]\\
&=\frac{\beta}{4}\big[1-(-1)^a\big]\big[1-(-1)^b\big]\\
&=\boxed{\beta ab}.
\end{aligned}
$$

综上，只有数据位全为 1 的分支得到 $e^{i\beta}$，满足 $P_k(\theta)$ 的功能。

------

<br>

### 2.8 Variable Elimination 变量消除

回到 2.5 节的例子。两个方向都要翻转 $x_2$，能否提前确定 $x_2$ 的值，从而少用一个 qubit？

将 $x_2$ 固定后，约束变为 $x_1=x_3$ 和 $x_1+x_4=1-x_2$. 当 $x_2=0$ 时，按 $x_1,x_3,x_4$ 的顺序有 110 和 001 两个解。当 $x_2=1$ 时，只剩下 000.

<figure markdown id="fig-elimination">
  ![固定第二位后，零分支有两个可行解，一分支只剩一个可行解](graph_related/variable_elimination_demo.svg){ width="730" }
  <figcaption>图 8　左图橙色位被固定后，右图只保留剩余三个变量。</figcaption>
</figure>

这里特别容易漏掉的是**要重新求解齐次方程**。此外，一次可以固定多个变量。设固定位置集合为 $J$，赋值为 $z$，剩余位置为 $R$，则子问题的约束为 $C_Rx_R=c-C_Jz$. 目标函数也要代入相同的 $z$，最后还要把这些位插回到原位置。固定 $h$ 个变量最多产生 $2^h$ 个分支，其中有的无解，有的只有一个解。实际执行的量子电路数应在检查各个分支后再统计。

#### **电路变浅以后，求解时间也会缩短吗？** { #q-elimination }

- **<span id="q-elimination-benefits">为什么可能变短？</span>** 固定变量后，理想情况下各个分支可以并行计算，每个分支需要的量子比特更少，电路也可能更浅。在硬件、测量次数和读出开销相近时，若编译后的每次电路执行用时更短，完成一批采样也会更快。看了文章的 Evaluation 之后，我还考虑了 NISQ（Noisy Intermediate-Scale Quantum，含噪声中等规模量子计算）设备上的噪声，较浅的电路还有机会减少门误差的累积。

- **<span id="q-elimination-costs">哪些开销可能抵消这部分节省？</span>** 固定变量会产生多个分支。每个需要量子电路的分支都要优化参数和采样，分支增多后，总采样量可能抵消单次执行省下的时间。以 4.6 节的 F2 为例，固定 0、1、2 个变量时，量子电路数分别为 1、2、3，单条电路的平均 CX 深度从 377 降到 176 和 153. 各分支合计的平均采样批数则从 30.0 增到 52.6 和 82.1，每批都是 1024 次测量。折合每个分支约为 30、26 和 27 批，增加的主要是优化和采样的次数。资源充足时，分支可以并行执行，但是并行度不够高就可能带来负的收益。

------

<br><br>

## 三、技术实现

### 3.1 问题模型 -> 量子电路

本次使用作者发布的 [HPCA 2025 Artifact](https://zenodo.org/records/14250942). 让 AI 总结一下各部分代码文件的主要功能：

<div markdown id="source-files">

| 处理过程 | 主要文件 | 观察的内容 |
| :--- | :--- | :--- |
| 建模 | lin_constr_bin_opt.py | 目标函数、松弛变量、增广矩阵和可行初态 |
| 求翻转方向 | linear_system.py | 主元列、自由变量和基础解 |
| 构造电路 | choco.py | 初态制备、各层参数、测量顺序 |
| 局部门分解 | circuit_components.py、hdi_decompose.py | 选择非零位置，做基变换和多控相位操作 |
| 优化、统计 | non_gradient.py、data_analyzer.py | COBYLA 实际调用次数、可行率和成功率 |
| 固定变量 | eliminate.py | 分支是否有解，是否还需要构造电路 |

</div>

以作者 testbed_cpu.py 中的五变量问题为例。以下代码中 $x_i$ 从 0 开始编号，和 Python 数组下标一致，与前面的分析不一致：

```python
m = LcboModel( )
x = m.addVars( 5, name = "x" )
m.setObjective( ( x[ 0 ] + x[ 1 ]) * x[ 3 ] + x[ 2 ], "max" )     # 目标函数
m.addConstr( x[ 0 ] + x[ 1 ] - x[ 2 ] == 0 )          # constraint0
m.addConstr( x[ 2 ] + x[ 3 ] - x[ 4 ] == 1 )          # constraint1
```

读取 m.lin_constr_mtx 可以得到增广矩阵 $[C\mid c]$. get_driver_bitstr( ) 去掉最后一列，只把 $C$ 传给 find_basic_solution( ). 对应的两组输出为：

$$
[C\mid c]=
\left[\begin{array}{rrrrr|r}
1&1&-1&0&0&0\\
0&0&1&1&-1&1
\end{array}\right],
$$

$$
D_{\rm row}=
\begin{bmatrix}
-1&1&0&0&0\\
-1&0&-1&1&0\\
1&0&1&0&1
\end{bmatrix}.
$$

$D_{\rm row}$ 的每一行是一个方向向量的转置，因为 $C$ 矩阵本身源空间的维度是 $5$，两个约束，所以零空间维度是 $3$，因此有三个方向向量 $u$.

这个类默认按 bit string 顺序找第一个可行解，本例得到 $\ket{00010}$. 对于 FLP、GCP、KPP，三个子类分别给出了直接构造初态的办法。还需要一个最优目标值来统计成功率，程序通过 Gurobi 求出这个值。

-----

<br>

### 3.2 对照 Qiskit 看一个驱动项

search_circuit( ) 中最主要的是以下两个循环。为便于阅读，省去了定义寄存器和 Parameter 的部分：

```python
# 数据位从全 0 开始，只在可行初态中取 1 的位置施加 X
for i in np.nonzero( self.model_option.feasible_state )[ 0 ]:
    qc.x( i )

for layer in range( num_layers ):
    # 用本层的 gamma 按目标函数值给各个基态加相位
    obj_compnt( qc, Ho_params[ layer ], self.model_option.obj_dct )

    # 按列表顺序加入局部驱动，本层各方向共用同一个 beta
    # anc_idx 指定辅助位，mcx_mode 选择多控 X 的分解方式
    commute_compnt(
        qc, Hd_params[layer], self.model_option.Hd_bitstr_list, anc_idx, mcx_mode )

# 所有层结束后测量数据位，反排经典位使读出的字符串从 x0 开始
qc.measure( range( num_qubits ), range( num_qubits )[ : : -1 ] )
```

最后一行反向指定经典位。Qiskit 打印 counts 时把高编号的经典位放在左边，这样读出的字符串最左端就是 $x_0$. 直接查看 Operator( qc ).data 时则要注意 qubit 0 对应矩阵下标的最低位。两种下标顺序混用，会把电路作用到错误的变量上。

commute_compnt( ) 对 Hd_bitstr_list 中的每一行依次执行下列操作。省去参数检查后，核心代码是：

```python
nonzero_indices = np.nonzero( hdi_vct )[ 0 ].tolist( )
hdi_bitstr = [ 0 if x == -1 else 1 for x in hdi_vct if x != 0 ]
driver_component( qc, nonzero_indices, anc_idx, hdi_bitstr, param, mcx_mode )
```

再往下看 apply_convert( ) 函数，能发现它和图 6 的编号顺序相反。论文保留第一位，源码保留最后一个活动位。源码从前往后执行 cx( q[ i + 1 ], q[ i ] )，最后对保留下来的一位执行 $H$ 和 $X$. 这里的 $X$ 就是式子中紧挨 $G$ 的那一个。反向操作中相邻的两个 $X$ 可以相消。

对于一个、两个活动位，相位操作分别直接调用 qc.p 和 qc.cp，更多活动位才使用图 7 的分组方法。

-----

<br>

### 3.3 参数是如何更新的

设按选定次序执行完一组局部驱动得到 $U_s(\beta_l)$，从第 $l-1$ 层到第 $l$ 层有

$$
\ket{\psi_l}=U_s(\beta_l)e^{-i\gamma_lH^o}\ket{\psi_{l-1}}.
$$

同一层里的所有方向共用一个 $\beta_l$，不同层各自有一对 $\{\beta_l,\gamma_l\}$. ChocoCircuit.get_num_params( ) 返回 num_layers * 2. 因此，重复 3 层有 6 个参数。第 2.1 节说明了其中 $\gamma_1$ 的特殊性，但是程序仍然给它保留了一个位置，为了更加简洁。

另一个容易混在一起的问题是，重复一层、重复一次测量和更新一次参数分别指什么。以三层、1024 shots 为例，一次参数评价按如下顺序完成：

1. 初始化时，经典程序从 $[0,2\pi)$ 随机取 6 个数。assign_parameters( ) 把这些角度绑定到已经编译好的电路上。
2. 从同一个初态出发，连续执行三层，最后才在计算基下测量。重复采样 1024 次，统计每种结果 $x$ 出现的次数 $N_x$.
3. 计算采样均值 $\widehat F=\sum\limits_x N_xF(x)/1024$. 最大化问题取负号后交给最小化程序。
4. SciPy 的 COBYLA 根据已评价的参数点在当前点附近作线性近似，在信赖域中选择下一组参数。以新参数重新执行电路，直到满足停止条件或用完函数评价预算。
5. 最后用返回的参数再采样 1024 次。这一次的 counts 用于计算最终的成功率和可行率。

所以优化过程中，每次只要把一个标量 $\widehat F$ 交给经典优化器。无需测出每个基态的复振幅，因为经典优化器也无法处理这个。程序统计的 nfev 是 COBYLA 实际评价目标函数的次数，加上最后一次采样，总共执行 nfev + 1 批电路，这里我们每一次都要做 $1024$ 次电路运行，所以总计要做 $1024(\mathrm{nfev}+1)$ 次电路运行。

-----

<br>

### 3.4 代码检查及修改

#### **目标函数和约束**

以一个三顶点的 KPP 为例。顶点分成大小为 1 和 2 的两组，三条边权依次为 1、2、4. 把哪一个顶点单独拿出来，决定跨组边权为 3、5 或 6. 论文要求的答案是 6. 原始 k_partition_problem.py 对跨组边权调用了 setObjective(..., "min")，得到的却是 3，修改后默认按 Fig. 7(c) 最大化。

Penalty 和 Cyclic 的原始电路在分解惩罚项时没有乘上经典评分所用的权重。修改后，两处使用同一个 $\lambda$，并按目标的方向决定符号。另外，Cyclic 依次选择互不重叠的同号单位系数约束，其余等式交给惩罚项。这样可以避免第二个环的交换破坏第一个环中 1 的个数。

#### **基础解和变量消除**

原来消元时调用了 matrix.astype( float )，没有接收返回值。若输入是整数矩阵，行归一化得到的小数在写回时会被截断。例如 $C=(2,1)$，把自由变量设为 1，实际得到 $(-1/2,1)^\mathsf{T}$. 这个向量虽然满足 $Cu=0$，却不能直接交给翻转电路。现在用浮点副本消元，在转成 bit 之前检查元素是否属于 $\{-1,0,1\}$，不满足时明确报错。

这也说明目前实现的适用范围。约束推导对一般线性等式成立，如何高效找到足够多的三值方向还需要单独解决。此次实验沿用作者提供的算例生成器，它会检查生成的基础解能否直接用作三值方向。

在变量消除中，没有自由方向的分支可以直接在经典端评价，计算目标函数。

项目包的 code 目录中，run_experiments.py 用于批量实验，reproduce_experiments.py 用于小规模测试，experiment_common.py 用于配置模拟器。这些脚本使用同一份经过修改的 chocoq. 对作者代码的改动逐项记录在 changes.patch 中。

------

<br><br>

## 四、实验测试

### 4.1 测试环境与统计方法

实验在服务器上使用 Qiskit Aer 的 statevector 模拟器完成。以下各表中，除特别注明的论文数据外，均为本次无噪声模拟或编译的结果。下面是 AI 对实验环境配置的列举：

| 项目 | 本次配置 |
| :--- | :--- |
| 处理器 | 2 颗 Intel Xeon Platinum 8352M，共 64 个物理核、128 个逻辑 CPU |
| 环境 | Linux x86-64，Python 3.10.22，Qiskit 1.2.4，Aer 0.15.1 |
| 经典计算 | NumPy 2.1.3，SciPy 1.14.0，Gurobi 13.0.3 |
| 编译 | optimization level 2，统一分解到 CX 和单比特门，无芯片耦合图 |
| 优化与采样 | COBYLA 最多 120 次目标评价，每次 1024 shots，$\lambda=10$ |

对每个算例先枚举全部二值取值，筛选出可行解并直接计算原目标函数，与 Gurobi 给出的最优值交叉检查。令 $\mathcal F_{\rm opt}$ 为**所有**最优解的集合。最终一批测量中，两个主要指标分别为，

$$
\begin{aligned}
\mathrm{ICR}=\frac{\sum\limits_{x\in\mathcal F}N_x}{1024}, \quad
\mathrm{SR}=\frac{\sum\limits_{x\in\mathcal F_{\rm opt}}N_x}{1024}.
\end{aligned}
$$

ICR（In-Constraints Rate）表示满足全部约束的比例，SR（Success Rate）表示命中任意最优解的比例。分母都取全部 shots，所以 $\mathrm{SR}\le\mathrm{ICR}$.

另外，culled_depth 的实现只保留操作数为两个 qubit 的门，重新计算这些门的电路深度。本次统一基本门集后，保留下来的就是 CX 门，记为 $d_{\rm CX}$. 两条不相交线路上的 CX 可以并行，因此这个深度一般小于 CX 门的总数。下文用 num_qubits 表示量子位数。

这里主要比较 SR、ICR 和 $d_{\rm CX}$，即 $3$ 个 metrics.

-----

<br>

### 4.2 小规模测试

首先做一个 $5$ 变量的小规模测试。对第 3.1 节的两条约束，若 $x_2=0$，只能得到 00010. 若 $x_2=1$，则 $x_0,x_1$ 恰好有一个为 1，且 $x_3=x_4$. 于是五个可行解的目标值可以全部列出。

| $x_0x_1x_2x_3x_4$ | 00010 | 01100 | 10100 | 01111 | 10111 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| $(x_0+x_1)x_3+x_2$ | 0 | 1 | 1 | 2 | 2 |

Gurobi 返回了 01111，但测得 10111 也要计入成功次数。本组固定随机种子为 42，前三行使用五层，后三行只改变 Choco-Q 的层数。

| 方法 | 层数 | 命中次数 | SR | ICR | $d_{\rm CX}$ |
| :--- | ---: | ---: | ---: | ---: | ---: |
| Penalty | 5 | 40 | 3.91% | 12.21% | 80 |
| Cyclic | 5 | 40 | 3.91% | 12.21% | 80 |
| HEA | 5 | 75 | 7.32% | 45.61% | 25 |
| Choco-Q | 1 | 181 | 17.68% | 100% | 62 |
| Choco-Q | 2 | 323 | 31.54% | 100% | 124 |
| Choco-Q | 3 | 524 | 51.17% | 100% | 186 |

前两行数据相同是有原因的。两条约束都同时含有正负系数，Cyclic 没有选出可直接用环形交换处理的行，最终执行的电路和 Penalty 相同，初始参数和采样种子也相同。

1. **关于层数与命中率。** Choco-Q 从一层加到两层、三层时，命中次数从 181 增至 323、524，两次加层分别多命中 142 和 201 次。三组的 ICR 均为 100%，两个最优态的合计命中率从 17.68% 提高到 51.17%. 每加一层，就增加一轮带有独立参数的目标演化和局部驱动，可进一步调整可行态之间的振幅。

2. **关于层数与 CX 深度。** 三条 Choco-Q 电路重复同一套目标门和局部驱动门，编译后的 $d_{\rm CX}$ 分别为 62、124、186，本算例每加一层增加 62. 实际 CX 门数分别为 70、140、210，同一深度层可以并行执行作用于不相交比特的 CX. 从一层到三层，测到最优解的频率约为原来的 2.90 倍，CX 深度则是原来的 3 倍。跨方法还要看每层的门结构。由于前面几种方法的驱动 Hamilton 比较简单，所以相对来说电路深度会浅一点。

-----

<br>

### 4.3 四种方法在三类问题上的综合表现

用作者提供的 generate_flp( )、generate_gcp( ) 和 generate_kpp( ) 各自生成算例，选取论文中的六种规模，每种 100 个。G2 在同一台服务器上按相同的软件版本、优化预算和采样次数补测。相关费用和边权均从 1 到 20 的整数中取值。同一算例的各个求解器共用相同的输入。下表中的 $n$ 包含松弛变量（把不等约束转换为等式约束），未计入分解多控门时使用的辅助位。

| 编号 | 问题规模 | $n$ | $m$ | 可行解个数 |
| :--- | :--- | ---: | ---: | ---: |
| F1 | FLP，$p=2,q=1$ | 6 | 3 | 4 |
| G1 | 3 个顶点，1 条边，3 种颜色 | 12 | 6 | 18 |
| K1 | 4 个顶点，3 条边，2 个 block | 8 | 6 | 4 或 6 |
| F2 | FLP，$p=3,q=2$ | 15 | 8 | 24 |
| G2 | 3 个顶点，2 条边，3 种颜色 | 15 | 9 | 12 |
| K2 | 6 个顶点，5 条边，3 个 block | 18 | 9 | 30、60 或 90 |

KPP 同一组内的可行解个数为什么会不同？以 K1 为例，两个 block 大小为 1 和 3 时，决定第一个 block 中的一个顶点，就确定了整个划分，共 $\binom41=4$ 种。大小均为 2 时，有 $\binom42=6$ 种。两个 block 各有自己的编号，调换编号后得到的是不同的 bit string，目标值可以相同。

K2 有 6 个顶点和 3 个编号固定的 block. 对每个算例，先从 6 个顶点中选出第一个 block 的成员，再从剩余顶点中选出第二个 block 的成员，最后的顶点全部放入第三个 block. 三种容量配置分别给出，

$$
\begin{aligned}
(1,1,4)&\longrightarrow \binom{6}{1}\binom{5}{1}=6\times5=30,\\
(1,2,3)&\longrightarrow \binom{6}{1}\binom{5}{2}=6\times10=60,\\
(2,2,2)&\longrightarrow \binom{6}{2}\binom{4}{2}=15\times6=90.
\end{aligned}
$$

每个 K2 算例的 block 容量已经给定，所以表中列的是该算例可能对应的三个计数。

#### **每种方法都只执行一层**

<figure markdown id="fig-results">
  ![一层时六组输入的平均成功率和可行率，Choco-Q 的可行率均为百分之百](graph_related/exp_benchmark_comparison.svg){ width="810" }
  <figcaption>图 9　均使用一层，未消除变量。每一组包含 100 个算例。</figcaption>
</figure>

六组共 600 个算例，每种方法都只执行一层时，Penalty、Cyclic、HEA 和 Choco-Q 的平均 SR 分别为 0.84%、9.15%、5.14% 和 38.56%，Choco-Q 显著高于前三者。Choco-Q 在六组上的 ICR 均为 100%，这其实是显然的，**因为 Choco-Q 的驱动 Hamilton 算符可以始终让状态在可行空间内转移**。各种方案的 SR 均呈现出 F2 < F1, G2 < G1, K2 < K1，这其实也不奇怪，**因为当问题规模扩大之后，一方面状态空间更大了，更难以在一层之内把最优解状态的概率提高；另一方面，对于 Choco-Q 这类从某一个可行解出发的算法而言，如果初态不是最优态，它甚至无法在一层（一步转移）后抵达最优态，更何谈测量出来呢？**

Cyclic 在 K1 上的两个数字也很有意思。ICR 为 99.96%，SR 为 26.99%. 检查每个算例的结果，其中有 73 个算例在最后一批测量中一次都没有命中。只看平均值，很容易以为每个算例都能以大约四分之一的概率得到最优解（）。

#### **四种方法均使用七层时的表现**

论文 Table II 的 Penalty、Cyclic 和 HEA 使用七层，Choco-Q 使用一层。本次在同一批算例上补测七层 Choco-Q，每批采样 1024 次，目标函数评价上限为 120 次。表中列出每组 100 个算例的平均 SR:

| 编号 | Penalty，7 层 | Cyclic，7 层 | HEA，7 层 | Choco-Q，1 层 | Choco-Q，7 层 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| F1 | 6.37% | 18.44% | 3.26% | 62.02% | 90.61% |
| G1 | 0.23% | 6.36% | 0.09% | 30.01% | 57.31% |
| K1 | 1.51% | 29.09% | 0.86% | 58.92% | 87.22% |
| F2 | 0.18% | 0.53% | 0.01% | 37.84% | 25.12% |
| G2 | 0.10% | 1.39% | 0.01% | 16.93% | 28.73% |
| K2 | 0.005% | 4.22% | 0.003% | 25.63% | 46.26% |

<figure markdown id="fig-deeper-baselines">
  ![六组算例的平均成功率、平均可行率、至少命中一次最优解的算例比例和平均 CX 深度](graph_related/exp_deeper_baselines.svg){ width="810" }
  <figcaption>图 10　(a) 平均 SR，(b) 平均 ICR，(c) 最后一批测量中至少命中一次最优解的算例比例，(d) 平均 CX 深度</figcaption>
</figure>

1. **关于可行率和成功率** 图 10(a) 中，即使只用一层，Choco-Q 在六组上的平均 SR 也都高于三种七层对照。图 10(b) 显示，Choco-Q 在两种深度下的 ICR 都是 100%. 每个局部驱动都保持约束，重复七层仍然如此。

2. **关于增加层数的收益？** Choco-Q 从一层增加到七层后，六组中至少命中一次最优解的算例数都增加了。以 G2 为例，一层能到达最优解的 30 个算例都命中了，七层又命中了 9 个一层内走不到最优解的算例。加层会多执行几轮局部驱动，使得原来一步不能转移到的状态可以在七步内转移到。其余 61 个算例的最优解都在初态所在的连通分量之外，重复同一套驱动仍然到不了。

3. **关于调七层参数的复杂性？** F2 中，一层平均评价了 27.67 次，七层平均评价了 119.84 次，其中 96 个七层算例用满了 120 次预算。七层电路的参数搜索空间显著上升，函数评价的次数也要升高。此外，复杂度的升高还带来 SR 的部分降低，比如 F2 类型的算例，增加层数反而使 SR 降低。

4. **增加的电路代价？** 以 F2 为例，七层 Penalty、Cyclic、HEA 的平均 $d_{\rm CX}$ 分别为 88、130、105. Choco-Q 从一层的 377 增至七层的 2633，恰好是 7 倍。同时，它平均执行的目标函数评价次数约为一层的 4.33 倍。前一个数字描述单条编译电路的 CX 深度，即电路单次运行的成本，后一个数字描述优化期间要跑多少批采样，即电路运行的次数，层数增加基本上会造成二者乘积倍的运行开销。

-----

<br>

### 4.4 为什么 Choco-Q 测到的都是可行解，却没有命中最优解 { #q-unreachable }

在图 9 的六组数据中，一层 Choco-Q 测到的解全部可行。但是 600 个算例中，有 202 个在最后一批测量中一次都没有得到最优解。对于这些输入，给优化器更多次尝试有没有用？

这其实是一个图论的问题，我在 run_experiments.py 中把每个可行解看成一个点，**理论上，可行空间上的全部点会构成一个完全图，即任何两个点之间都可以直接通过某一个 $u_0$ 转移。但是，要记住一个问题，前面在求解 $[C|0]$ 这个齐次线性方程组时，得到 $D_{\mathrm{row}}$ 只是零空间的一组基，不是零空间的全部向量，这就使得有一部分原来可以“一步转移”的状态对，需要多步转移，甚至无法转移，也就是最终不是一个完全图，甚至不止一个连通分量**。若两个点的差是程序选出的某个方向 $u$ 或 $-u$，就把它们连起来。接下来分三步检查：

1. **最基本的连通性如何？** 从可行初态出发，沿边反复扩展，检查所在连通分量中有没有最优解。
2. **是否可以一步转移？** 按电路中各个驱动项的顺序，每次保留原地不动和沿该方向转移两种可能，只做一次状态转移。
3. **最后有没有测到？** 用 COBYLA 返回的参数采样 1024 次，只要其中一次命中任意最优解，这个算例就计入最后一列。

| 编号 | 算例数 | 有连通性 | 可以一步转移 | 至少命中一次 |
| :--- | ---: | ---: | ---: | ---: |
| F1 | 100 | 100 | 100 | 94 |
| G1 | 100 | 70 | 70 | 57 |
| K1 | 100 | 100 | 100 | 92 |
| F2 | 100 | 100 | 93 | 71 |
| G2 | 100 | 39 | 30 | 30 |
| K2 | 100 | 68 | 63 | 54 |
| **合计** | **600** | **477** | **456** | **398** |

<figure markdown id="fig-reachability">
  ![六组算例按实际命中、一层内有路径但未命中、需要多层和没有路径分类](graph_related/exp_reachability.svg){ width="810" }
  <figcaption>图 11　单层 Choco-Q 的可达性和采样结果。每组包含 100 个算例</figcaption>
</figure>

图 11 把 202 个没有命中的算例按路径情况分开：

- **123 个没有通往最优解的路径**，其中 G1 有 30 个，G2 有 61 个，K2 有 32 个。只要初态和方向集合不变，重复多少层都走不出去。
- **另有 21 个图上有路，但一层走不完**，其中 F2 有 7 个，G2 有 9 个，K2 有 5 个。
- **剩下 58 个在一层内有路，但是实际没有测到 hit**. 路径分析没有考虑不同路径混合时振幅相消等问题，仅凭最后 1024 次测量没有命中，还无法区分成功概率严格为 0 和成功概率很小这两种情况，毕竟我只是从可达性的角度来分析。


**为什么有的可行点到不了？** 把 $D_{\mathrm{row}}$ 中的方向对应到图上的边，就能看出零空间的基和实际可走的路径之间差在哪里。若 $x$ 和 $y$ 都可行，$y-x$ 确实能写成基向量的线性组合。电路每次只能沿一个已经编入的方向转移，且每一步的结果都必须落在 $\{0,1\}^n$ 中。线性组合可能给出合法的终点，但把它拆成几步后，中间某一步可能会越出二值范围。

例如，取五个二值变量，约束为 $x_1-x_3+x_4-x_5=0$ 和 $x_2+x_3-x_4-x_5=0$. 依次令自由变量 $x_3,x_4,x_5$ 中的一位取 1，其余取 0，得到三个驱动方向，

$$
\begin{aligned}
u&=(1,-1,1,0,0)^\mathsf{T},\\
v&=(-1,1,0,1,0)^\mathsf{T},\\
w&=(1,1,0,0,1)^\mathsf{T}.
\end{aligned}
$$

两条约束相加得到 $x_1+x_2=2x_5$，所以 $x_1=x_2=x_5$，再代回得到 $x_3=x_4$. 四个可行点如图 12. 从 $00000$ 出发，先加 $u$ 会让 $x_2$ 变成 $-1$，先加 $v$ 会让 $x_1$ 变成 $-1$. 事实上，$u$ 和 $v$ 都要求前两位一增一减，与可行点的 $x_1=x_2$ 冲突，所以它们及其反向都无法执行。可以沿 $w$ 走到 $11001$，但这个方向只改变第 1、2、5 位，第 3、4 位会一直等于 0.

<figure markdown id="fig-basis-reachability">
  ![四个可行点分成两组，每组由方向 w 相连。橙色虚线表示需要额外加入的方向 u 加 v](graph_related/basis_reachability.svg){ width="460" }
  <figcaption>图 12　实线为已有方向可以执行的转移。橙色点为初态，蓝色点为目标点，橙色虚线表示可以额外加入的一条边。</figcaption>
</figure>

若把 $u+v=(0,0,1,1,0)^\mathsf{T}$ 作为单独的驱动项编入电路，就可以同时翻转第 3、4 位，从 $00000$ 直接到 $00110$. 这个方向仍满足 $C(u+v)=0$，因而增加了跨连通分量的边，同时保持约束。在原有电路里，增加层数只会重复走已有的边，所以原来不可达的状态经过若干层之后还是不可达。

-----

<br>

### 4.5 图着色问题中的一个反例

上一节中，G1 有 30 个算例从初态到不了任何最优解。取图 1(b) 中的算例，看看程序选出的六个翻转方向把哪些染色连在了一起。图中只有顶点 1、2 相邻，颜色 1、2、3 的费用分别是 10、20、11. 为便于画图，将三个顶点的颜色直接写在一起。例如 123 表示顶点 1 染颜色 1，顶点 2 染颜色 2，顶点 3 染颜色 3. 它对应的是一个 12 位的计算基态，$3 \times 3 + 3 = 12$.

第 2.1 节算出了 18 种合法染色。由于顶点 1 和 2 必须用不同颜色，选最便宜的两种只需 $10+11=21$. 第三个顶点可以重复使用其中任意一种，所以最优解有 131、133、311 和 313 四个。

**原始电路使用 $6$ 个驱动方向**. 把 12 位向量分成四组，前三组分别对应三个顶点的染色位 $(x_{i1},x_{i2},x_{i3})$，最后一组是边 $(1,2)$ 的松弛位 $(t_1,t_2,t_3)$. 每个顶点满足 $\sum\limits_{k=1}^3 x_{ik}=1$，每种颜色满足 $x_{1k}+x_{2k}+t_k=1$. 在对应的齐次方程 $Cu=0$ 中，程序依次将 $x_{22},x_{23},x_{32},x_{33},t_2,t_3$ 对应的自由分量设为 1，其余自由分量都取 0，得到下表中的六个方向。每行的四组数按列拼成一个 12 维列向量。

| 方向 | 顶点 1 | 顶点 2 | 顶点 3 | 松弛位 | 对应的边举例 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| $u_1$ | $(1,-1,0)$ | $(-1,1,0)$ | $(0,0,0)$ | $(0,0,0)$ | $123\leftrightarrow213$ |
| $u_2$ | $(1,0,-1)$ | $(-1,0,1)$ | $(0,0,0)$ | $(0,0,0)$ | $133\leftrightarrow313$ |
| $u_3$ | $(0,0,0)$ | $(0,0,0)$ | $(-1,1,0)$ | $(0,0,0)$ | $121\leftrightarrow122$ |
| $u_4$ | $(0,0,0)$ | $(0,0,0)$ | $(-1,0,1)$ | $(0,0,0)$ | $121\leftrightarrow123$ |
| $u_5$ | $(1,-1,0)$ | $(0,0,0)$ | $(0,0,0)$ | $(-1,1,0)$ | $133\leftrightarrow233$ |
| $u_6$ | $(1,0,-1)$ | $(0,0,0)$ | $(0,0,0)$ | $(-1,0,1)$ | $123\leftrightarrow323$ |

$u_1$ 和 $u_2$ 交换顶点 1、2 的颜色，$u_3$ 和 $u_4$ 只改变孤立顶点 3 的颜色，$u_5$ 和 $u_6$ 改变顶点 1 的颜色并同步调整松弛位。每个局部驱动项 $H_c(u_i)=T_{u_i}+T_{-u_i}$ 可以沿对应的边双向转移。图中给每种方向标了一条代表性的实线。

<figure markdown id="fig-g1">
  ![18 种可行染色分成两组，初态与全部四个最优解分居两侧，虚线为增加方向后的一条边](graph_related/g1_connectivity.svg){ width="655" }
  <figcaption>图 13　G1 算例的转移图。实线来自六个原始方向，橙色虚线是补充方向产生的三条边之一。橙色点为初态，蓝色点为最优解。</figcaption>
</figure>

先不看虚线。从 123 出发，沿实线无论走多少步，前两位只能是 12、21 或 32. 四个最优解全在右边。目标演化只能改变相位，驱动演化只能沿实线混合。因此，**在这个初态和这组方向下，任取层数和参数，测到最优解的概率都为 0.**

#### **假设补充一个翻转方向？** { #q-extra-direction }

如果把 123 改成 133，只需将顶点 2 由颜色 2 改成颜色 3. 按上表的位序，颜色 2 空了出来，所以 $t_2$ 要从 0 变到 1，颜色 3 被占用，$t_3$ 从 1 变到 0. 两个完整赋值相减，得到，

$$
u_7=(0,0,0,\;0,-1,1,\;0,0,0,\;0,1,-1)^\mathsf{T}.
$$

这个方向满足 $Cu_7=0$. 把它放在六个基础解之后，可以连接 121 和 131、122 和 132、123 和 133. 直接用状态向量检查，固定 $\beta=\pi/4$ 时，原来在 121 和 123 上的概率各为 $1/8$. 新增操作把各自的一半分给 131 和 133，命中最优解的概率从 0 变为 $1/16+1/16=1/8$.

#### **在 100 个输入上验证**

对每个 G1 算例，选边上编号较大的顶点，在颜色 2、3 之间作双向转移，同时改变对应的松弛变量，即新增一个我们正缺的驱动方向。

| 100 个 G1 算例 | 原六个方向 | 加一个方向 |
| :--- | ---: | ---: |
| 从初态可达的可行解数 | 9 | 18 |
| 一层转移路径可覆盖某个最优解的算例数 | 70 | 100 |
| 最后一批测量至少命中一次的算例数 | 57 | 67 |
| 平均 SR | 30.01% | 40.11% |
| 平均 ICR | 100% | 100% |
| 平均 $d_{\rm CX}$ | 167.33 | 199.33 |

原来 30 个完全无法到达最优解的算例中，有 15 个在修改后实际测到了最优解。把两次结果逐个比较，32 个算例的 SR 上升，46 个持平，22 个下降。图 13 就属于持平的情况。虽然手动指定 $\beta=\pi/4$ 已经能得到 $1/8$ 的概率，两次由 COBYLA 返回的参数却都没有在最后 1024 次采样中命中。这个结果也说明，找到一条通路、给这条通路分配足够的振幅和找到合适的参数，是两回事，找到通路会使原来概率为 0 的态出现，但是后面混合的阶段可能又会出现抵消等等问题。

-----

<br>

### 4.6 Variable Elimination 和辅助位

#### **如何统计成功率**

论文 Table II 的脚注注明，Choco-Q 消去一个变量。因此，我将 4.3 节的 600 个输入再按此设置测试一遍。程序先统计每个变量在所选方向中出现的次数，取次数最多的一位，分别固定为 0 和 1. 对每个分支，先由 Gurobi 检查可行性，再从该分支的一个可行解出发优化一层电路。

这 600 个输入在固定一位后，两个分支都需要运行电路。设两条电路最后各测 1024 次，将被固定的 bit 插回原位置，分别统计命中**原问题最优解**的次数 $N_0,N_1$. 阅读 eliminate.py 时，发现有两种统计方式值得区分：

- 将两批 counts 合在一起，在 2048 次测量中随机抽一次，命中率为 $(N_0+N_1)/2048$.
- Eliminate_variables.evaluation( ) 取各分支成功率的最大值，得到 $\max(N_0,N_1)/1024$.

| 编号 | 不消除 | 合并两批测量 | 取较高的分支 SR | 论文 Table II |
| :--- | ---: | ---: | ---: | ---: |
| F1 | 62.02% | 50.99% | 99.98% | 99.8% |
| G1 | 30.01% | 66.17% | 90.19% | 69.7% |
| K1 | 58.92% | 54.58% | 85.45% | 86.1% |
| F2 | 37.84% | 18.48% | 36.97% | 54.0% |
| G2 | 16.93% | 23.81% | 34.59% | 67.1% |
| K2 | 25.63% | 33.06% | 51.66% | 52.6% |

一个很直观的情况是，原问题只有一个最优解，固定的那一位在最优解中为 0. 即使第一条电路 1024 次全中，第二条电路也一定一次都不中。此时按前一种方法统计为 50%，按后一种方法统计为 100%.

本次 F1、K1 和 K2 取最高分支 SR 后与论文的数值比较接近，G1、F2 和 G2 仍有明显差异。论文只给出了消去的变量数，仅凭该表无法确定作者合并各分支结果的具体办法。

#### **继续消除变量**

下表比较 F2 和 G2 各自的前 10 个算例，每组都测试固定 0 至 3 位。$h$ 表示固定的变量数，可行分支数和量子电路数均对 10 个算例取平均。“单条深度”是实际生成的所有子电路的 $d_{\rm CX}$ 均值。“采样批数”把每个输入的所有分支在优化过程中和优化结束后的采样次数相加，再对 10 个输入取平均，每一批为 1024 shots.

| 编号 | $h$ | 可行分支数 | 量子电路数 | 单条深度 | 采样批数 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| F2 | 0 | 1 | 1 | 377 | 30.0 |
| F2 | 1 | 2 | 2 | 176 | 52.6 |
| F2 | 2 | 3 | 3 | 153 | 82.1 |
| F2 | 3 | 5 | 5 | 121 | 132.2 |
| G2 | 0 | 1 | 1 | 369.6 | 21.4 |
| G2 | 1 | 2 | 2 | 269.4 | 42.7 |
| G2 | 2 | 3.3 | 3.3 | 206.6 | 78.1 |
| G2 | 3 | 5 | 5 | 158.2 | 110.4 |

<figure markdown id="fig-elimination-tradeoff">
  ![F2 和 G2 固定零到三个变量时单条 CX 深度下降，合计采样批数上升](graph_related/exp_elimination_tradeoff.svg){ width="810" }
  <figcaption>图 15　F2 和 G2 固定 0 至 3 位时，单条电路的平均 CX 深度和每个算例所有分支的平均采样批数。</figcaption>
</figure>

图 15 中，F2 固定一位后，单条电路的平均 CX 深度从 377 降至 176，固定两位后降至 153. 从固定两位增加到三位时，F2 的单条深度由 153 降至 121，平均采样批数由 82.1 增至 132.2. G2 的单条深度由 206.55 降至 158.22，平均采样批数由 78.1 增至 110.4. 固定三位后，F2、G2 的 20 个算例各有 8 个候选分支，其中恰好 5 个可行，且这 5 个分支都要单独运行量子电路。所以，消除变量是否能带来性能上的收益其实很难确定，要考虑的因素：

- 分支数增加，但不是 $2$ 的指数幂的趋势，因为部分分支可以直接舍弃；
- 分支数增加，各分支之间是否能做到完全地并行；
- 单个分支的电路深度降低，执行开销降低；
- 总的采样次数升高，函数评价的开销增加。

但是，有一点是比较稳定的，由于电路深度的降低，在含噪环境内的错误率会受到遏制。

#### **使用更多辅助位是否能降低深度**

由于文章中对 $P_k(\theta)$ 的分解使用了分组，那么如果增加分组的数量会如何？保持一层、不消除变量，只改变 mcx_mode. 对下表中六组的第一个输入分别编译一次。下表中的 qubit 数包括数据位和辅助位，constant 模式会使用 $2$ 个辅助位，linear 模式会使用 $n$ 个辅助位。

| 编号 | constant 的 qubit 数 | linear 的 qubit 数 | constant 的 $d_{\rm CX}$ | linear 的 $d_{\rm CX}$ |
| :--- | ---: | ---: | ---: | ---: |
| F1 | 8 | 12 | 44 | 44 |
| G1 | 14 | 24 | 167 | 167 |
| K1 | 10 | 16 | 114 | 114 |
| F2 | 17 | 30 | 377 | 485 |
| G2 | 17 | 30 | 393 | 573 |
| K2 | 20 | 36 | 387 | 387 |

F1、G1、K1 和 K2 的两种模式编译后有相同的 CX 深度。以 K2 为例，linear 模式多用了 16 个 qubit，两种模式的 CX 深度均为 387，CX 门数均为 560. F2 和 G2 的 linear 模式都多用了 13 个 qubit，CX 深度分别增加 108 和 180. 所以增加分组数量基本不会有电路深度上的收益。

-----

<br>

### 4.7 回看部分论文实验 { #q-hardware-noise }

回头再读 Evaluation，B、C 两部分的测试环境有很大差别。

**Algorithmic Evaluation** 使用无噪声模拟器。

**Evaluation on Real-world Quantum Platforms** 则在 IBM Fez、Osaka 和 Sherbrooke 上测试 F1、G1、K1. 将论文 Fig. 11 和 Table II 放在一起看，Choco-Q 在真机上的 SR 和 ICR 都有明显下降，它的绝对成功率仍显著低于无噪声模拟的结果，最明显的是在真机上 Choco-Q 无法维持 100% 的 ICR.

**真机的误差会在电路执行和读出两个阶段影响结果。执行时，门操作误差、串扰和能量弛豫都有可能让状态转移到不可行的计算基态，降低可行率 ICR. 退相位会削弱电路依赖的干涉，可能降低测到最优解的概率，也就是成功率 SR. 测量时，即使量子态仍在可行子空间内，读出误差也可能把可行解记录成不满足约束的比特串。电路较深时，量子位通常要经历更多门操作和更长的演化时间，误差也更容易积累。** 这下真的感受到了量子算法在理论上的可行性与实际运行之间的 huge gap.

-----

<br><br>

## 五、心得体会

我选择 Choco-Q 这篇文章是因为其问题描述非常清晰，不需要大量的其他的量子算法的铺垫和支撑，在课程的基础之上已经可以比较好地理解。首先我将论文通读了一遍，从 baseline 的 Penalty-based 与 Cyclic Hamilton-based 两种算法的区别与不足，到理解 Choco-Q 算法及其若干优化方案，我基本明白使用量子算法解决二值优化问题整体的 workflow. 不过阅读过程之中确实遇到很多的障碍，但是经过询问 AI，能够比较顺利地搞懂。我觉得 Choco-Q 这个工作使用到的基本的思想包括但不限于：

1. **从约束找驱动方向。** 对满足 $Cx=c$ 的赋值 $x$，若想移到仍然可行的 $x+u$，就要满足 $Cu=0$.
2. **用多个方向扩展可达范围。** 单个方向提供的转移边有限，选取多个方向可以增加转移路径。
3. **把合法转移写成对易驱动项。** 将正反两个方向合成 $H_c(u)=T_u+T_{-u}$，保证厄米性且与每个约束算符对易。
4. **把局部演化串行执行。** 每一步都保持约束，从可行初态出发，顺次执行局部演化就能保持可行性，无需 Trotter 分解。
5. **按本征子空间化简局部演化。** 将态按 $H_c(u)$ 的本征值 $+1$、$-1$ 和 $0$ 分解。演化只给三个分量分别乘上 $e^{-i\beta}$、$e^{i\beta}$ 和 1. 把局部演化转换为三个本征子空间上演化的叠加（三个本征子空间各自的演化容易实现）。
6. **用酉变换把演化做成相位门。** 酉门 $G$ 保持内积，可以把相互正交的本征子空间映到计算基中的相应子空间。先用 $G$ 换基，再用对角门 $D$ 加相位，最后用 $G^\dagger$ 换回原基，就得到局部演化的电路分解 $G^\dagger D G$，用到了酉门很好的性质。

根据前面的分析与实验，其实我认为当前仍然存在一些问题，比如：

1. **可达性**。由于驱动方向的集合 $\Delta$ 只是约束矩阵零空间的一组基，虽然这叫零空间，但是该空间不具有完备性（比如，$u_1=(1,0)$，$u_2=(1,-1)$，虽然零空间存在一个向量 $u_3=u_1-u_2=(0,1)$，但是，实际执行只能做 $\{u_1, u_2, u_1+u_2\}$ 这些转移，不能做 $u_3$ 这步转移），所以选择出来的这组基或许不能保证我的初态与最优态之间存在转移路径，最优态根本不可达，导致最终最优态测量的概率一定为 0.

2. **最优态的概率**。假设驱动方向足够多，可行空间成为一个连通分量。但是由于振幅之间相加相消的情况存在，不能保证最优态的振幅不会因此变为 0. 感觉 Choco-Q 的 Driver Hamiltonian 确实在理想情况下保证了约束 100% 被满足，但是“如何提高最优态的振幅”这个问题它暂时没有提出针对性的优化方案。

3. **错误率**。在模拟实验中，Choco-Q 是 100% 满足约束的，且 SR 也远高于其他的几种算法。但论文显示，在 IBM 的真机平台上，Choco-Q 的约束满足比例已经远低于 100%，同时 SR 也已经跌至不足 10%，而这仅仅是 F1/G1/K1 这些规模比较小的算例。因此，真机的 error 会对量子算法的效果产生极大的影响（破坏性的影响），由于 Choco-Q 的电路深度相对比较深，更容易产生 error.

总之，这次期末项目给予我一个机会，完整学习除了课堂上介绍的量子算法以外的其他量子算法，帮助我加深对量子计算的理解，尤其是“当前量子算法受限于物理真机平台的 error rate“这句话究竟意味着什么。

------

<br>

## 参考资料

1. Debin Xiang, Qifan Jiang, Liqiang Lu, Siwei Tan, Jianwei Yin. *Choco-Q: Commute Hamiltonian-based QAOA for Constrained Binary Optimization*. HPCA, 2025. [论文](https://liqianglu-zju.github.io/files/conference/2025/HPCA_2025_Choco-Q.pdf)
2. Siwei Tan, Congliang Lang, Liang Xiang, et al. *QuCT: A Framework for Analyzing Quantum Circuit by Extracting Contextual and Topological Features*. MICRO, 2023. [论文](https://jiemingyin.github.io/docs/MICRO2023.pdf)
3. JanusQ. Choco-Q 的公开实现与论文复现材料。 [开源代码](https://github.com/JanusQ/Choco-Q) · [HPCA 2025 Artifact](https://zenodo.org/records/14250942)
4. JanusQ. HPCA 2025 课程教程。 [Janus 3.0 Tutorial](https://janusq.github.io/HPCA_2025_Tutorial/)

<style>
.md-typeset #report-questions {
  border: 1px solid var(--md-default-fg-color--lighter, #aab1bc);
  border-radius: .4rem;
  margin: 1rem 0;
  padding: .7rem .9rem;
}
.md-typeset #report-questions > p:first-child { margin-top: 0; }
.md-typeset #report-questions > ol:last-child { margin-bottom: 0; }
.md-typeset #phase-trace :is(.md-typeset__table, table) { width: 100%; }
.md-typeset #phase-trace table { display: table; }
.md-typeset #phase-trace table :is(th, td) {
  padding: .72em .25em;
  min-width: 0;
  vertical-align: middle;
  white-space: nowrap;
}
@media screen {
  .md-typeset #fig-methods figcaption, .md-typeset #fig-models figcaption { max-width: 100%; text-wrap: balance; }
  .md-typeset p:has(+ #fig-methods) .arithmatex { display: inline-block; }
  .md-typeset p:has(+ #source-files) { text-wrap: pretty; }
}
@media screen and (max-width: 36em) {
  .md-typeset #serial-constraint-expectation + .arithmatex .katex-display { font-size: .71em; }
  .md-typeset #serial-state-expansion + .arithmatex .katex-display { font-size: .64em; }
  .md-typeset #joint-matrix-series + .arithmatex .katex-display { font-size: .78em; }
  .md-typeset #joint-matrix-entries + .arithmatex .katex-display { font-size: .88em; }
  .md-typeset #joint-matrix-state + .arithmatex .katex-display { font-size: .83em; }
  .md-typeset #joint-taylor-expansion + .arithmatex .katex-display { font-size: .64em; }
  .md-typeset #serial-taylor-expansion + .arithmatex .katex-display { font-size: .60em; }
  .md-typeset #constraint-preservation + .arithmatex .katex-display { font-size: .85em; }
  .md-typeset #direction-action + .arithmatex .katex-display { font-size: .71em; }
  .md-typeset #driver-expansion + .arithmatex .katex-display { font-size: .65em; }
  .md-typeset #converted-inner-product + .arithmatex .katex-display { font-size: .88em; }
  .md-typeset #conversion-xor + .arithmatex .katex-display { font-size: .84em; }
  .md-typeset #slack-coefficients + .arithmatex .katex-display { font-size: .79em; }
  .md-typeset #slack-expanded + .arithmatex .katex-display { font-size: .71em; }
  .md-typeset #source-files :is(.md-typeset__table, table) { width: 100%; }
  .md-typeset #source-files table { display: table; table-layout: fixed; }
  .md-typeset #source-files :is(th, td) {
    min-width: 0;
    padding: .58em .35em;
    font-size: clamp(12px, 3.42vw, 15px);
    overflow-wrap: anywhere;
    vertical-align: middle;
  }
  #source-files th:first-child { width: 22%; }
  #source-files th:nth-child(2) { width: 47%; }
  #fig-methods img, #fig-models img { width: min(100%, 330px); aspect-ratio: 1 / 1.91; }
  #fig-layers img { width: min(100%, 440px); aspect-ratio: 1 / 1.18; }
  #fig-deeper-baselines img { width: min(100%, 440px); aspect-ratio: .497 / 1; }
  #fig-elimination-tradeoff img { width: min(100%, 440px); aspect-ratio: 1 / 1.40; }
  #fig-methods + .md-typeset__scrollwrap :is(th, td) { font-size: clamp(13px, 3.6vw, 15px); padding: .6em .45em; }
  #fig-tree-bidir img { width: 100%; aspect-ratio: 1 / 1.44; }
  .md-typeset #phase-trace table :is(th, td) {
    padding: .62em .12em;
    font-size: clamp(11px, 3.42vw, 16px);
  }
  #phase-trace .katex { font-size: 1em; }
  #phase-trace .katex-base:has(> .mord > .msupsub) > .katex-strut { display: none; }
  #phase-trace th:nth-child(even) .katex-base > .mord:has(> .msupsub),
  #phase-trace td .katex-base > .mord:has(> .msupsub) {
    display: block;
    margin-bottom: .2em;
  }
}
</style>
