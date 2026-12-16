<style>
.md-typeset .code-compare {
  display: grid;
  grid-template-columns: repeat(var(--code-pane-count, 3), minmax(0, 1fr));
  gap: 0.65rem;
  margin: 1.2em 0 1.65em;
  align-items: stretch;
}
@media screen and (max-width: 48em) {
  .md-typeset .code-compare {
    grid-template-columns: 1fr;
  }
}
.md-typeset .code-pane {
  display: flex;
  flex-direction: column;
  min-width: 0;
  border: 1.5px solid #2d3748;
  border-radius: var(--code-radius);
  background-color: #000000;
  overflow: hidden;
  box-shadow: 0 0.2rem 0.6rem rgba(0, 0, 0, 0.22);
}
.md-typeset .code-pane:nth-child(3),
.md-typeset .code-pane.trace-err {
  border-color: #7f2933;
}
.md-typeset .code-pane .pane-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.4em;
  padding: 0.44em 0.78em;
  background-color: #141820;
  border-bottom: 1px solid #303846;
  font-size: 0.8em;
  line-height: 1.35;
}
.md-typeset .code-pane:nth-child(3) .pane-head,
.md-typeset .code-pane.trace-err .pane-head {
  background-color: #241216;
  border-bottom-color: #6b2630;
}
.md-typeset .code-pane .pane-title {
  font-weight: 500;
  color: #ffffff;
  white-space: nowrap;
}
.md-typeset .code-pane:nth-child(3) .pane-title,
.md-typeset .code-pane.trace-err .pane-title {
  color: #ff9da4;
}
.md-typeset .code-pane .pane-file {
  font-family: var(--md-code-font-family);
  font-size: 0.88em;
  color: #9cdcfe;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.md-typeset .code-pane:nth-child(3) .pane-file,
.md-typeset .code-pane.trace-err .pane-file {
  color: #f48771;
}
.md-typeset .code-pane .highlight {
  flex: 1;
  display: flex;
  flex-direction: column;
  margin: 0 !important;
  background: transparent !important;
}
.md-typeset .code-pane pre {
  flex: 1;
  margin: 0 !important;
}
.md-typeset .code-pane .md-code__nav,
.md-typeset .code-pane .md-clipboard {
  display: none !important;
}
.md-typeset .code-pane pre > code {
  --pane-pad-x: 0.75em;
  font-size: 0.72em !important;
  line-height: 1.5 !important;
  padding: 0.72em var(--pane-pad-x) !important;
  background-color: #000000 !important;
  color: #ffffff !important;
  border-radius: 0 !important;
  white-space: pre;
  overflow-x: auto;
}
/* 独立代码块同步应用 VS Code Dark High Contrast 配色 */
.md-content__inner > .highlight > pre > code {
  background-color: #000000 !important;
  color: #ffffff !important;
  border: 1.5px solid #2d3748;
}
/* VS Code Dark High Contrast (hc_black) 语法高亮色板 */
.md-typeset .highlight pre > code {
  --md-code-fg-color: #ffffff;
  --md-code-hl-keyword-color: #c586c0;
  --md-code-hl-function-color: #dcdcaa;
  --md-code-hl-number-color: #b5cea8;
  --md-code-hl-string-color: #ce9178;
  --md-code-hl-constant-color: #4ec9b0;
  --md-code-hl-special-color: #f44747;
}
.md-typeset .highlight pre > code .k,
.md-typeset .highlight pre > code .kd,
.md-typeset .highlight pre > code .kp,
.md-typeset .highlight pre > code .cp { color: #c586c0 !important; }
.md-typeset .highlight pre > code .kt,
.md-typeset .highlight pre > code .kr,
.md-typeset .highlight pre > code .kc { color: #569cd6 !important; }
.md-typeset .highlight pre > code .nf,
.md-typeset .highlight pre > code .fm { color: #dcdcaa !important; }
.md-typeset .highlight pre > code .nb,
.md-typeset .highlight pre > code .bp { color: #4ec9b0 !important; }
.md-typeset .highlight pre > code .nv,
.md-typeset .highlight pre > code .no { color: #9cdcfe !important; }
.md-typeset .highlight pre > code .nl { color: #4fc1ff !important; }
.md-typeset .highlight pre > code .n  { color: #ffffff !important; }
.md-typeset .highlight pre > code .mi,
.md-typeset .highlight pre > code .mh,
.md-typeset .highlight pre > code .mf,
.md-typeset .highlight pre > code .m  { color: #b5cea8 !important; }
.md-typeset .highlight pre > code .s,
.md-typeset .highlight pre > code .s1,
.md-typeset .highlight pre > code .s2,
.md-typeset .highlight pre > code .cpf { color: #ce9178 !important; }
.md-typeset .highlight pre > code .c,
.md-typeset .highlight pre > code .c1,
.md-typeset .highlight pre > code .cm { color: #7ca668 !important; }
.md-typeset .highlight pre > code .o,
.md-typeset .highlight pre > code .p  { color: #d4d4d4 !important; }

.md-typeset .code-pane .highlight .hll {
  margin: 0 calc(-1 * var(--pane-pad-x)) !important;
  padding: 0 var(--pane-pad-x) !important;
  background-color: rgba(79, 193, 255, 0.16) !important;
  box-shadow: 3px 0 0 0 #4fc1ff inset !important;
}
.md-typeset .code-pane:nth-child(3) .highlight .hll {
  background-color: rgba(244, 71, 71, 0.22) !important;
  box-shadow: 3px 0 0 0 #f44747 inset !important;
}
@media print {
  .md-typeset .code-compare {
    grid-template-columns: repeat(var(--code-pane-count, 3), minmax(0, 1fr)) !important;
    gap: 0.45rem;
    break-inside: avoid;
    page-break-inside: avoid;
  }
  .md-typeset .code-pane,
  .md-typeset .code-pane .pane-head,
  .md-typeset .code-pane pre > code,
  .md-content__inner > .highlight > pre > code {
    box-shadow: none;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .md-typeset .code-pane pre > code,
  .md-content__inner > .highlight > pre > code {
    font-size: 0.66em !important;
    white-space: pre-wrap !important;
    overflow-wrap: break-word;
    word-break: break-word;
  }
}
/* 分组多行配对表（支持 rowspan 按组斑马纹与细分隔线） */
.md-typeset table.paired-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0;
  border: 0.05rem solid var(--md-typeset-table-color);
  border-radius: var(--code-radius);
  overflow: hidden;
  font-size: 0.94em;
  margin: 1em 0 1.5em;
}
.md-typeset table.paired-table th,
.md-typeset table.paired-table td {
  padding: 0.48em 0.68em;
}
.md-typeset table.paired-table th {
  background-color: var(--table-head-bg);
  font-weight: 500;
  text-align: left;
  border-bottom: 0.05rem solid var(--md-typeset-table-color);
}
.md-typeset table.paired-table th.num,
.md-typeset table.paired-table td.num {
  text-align: center;
  white-space: nowrap;
}
.md-typeset table.paired-table tbody:nth-of-type(even) {
  background-color: var(--table-stripe-bg);
}
.md-typeset table.paired-table tbody + tbody tr:first-child td {
  border-top: 0.06rem solid var(--md-typeset-table-color);
}
.md-typeset table.paired-table tbody tr + tr td {
  border-top: 0.05rem solid var(--md-default-fg-color--lightest);
}
.md-typeset table.paired-table td.grp-name {
  vertical-align: middle;
  font-weight: 700;
  border-right: 0.05rem solid var(--md-typeset-table-color);
  width: 15%;
}
.md-typeset table.paired-table td.fn-cell {
  white-space: nowrap;
}
.md-typeset table.paired-table td.grp-reason {
  vertical-align: middle;
  border-left: 0.05rem solid var(--md-typeset-table-color);
  width: 29%;
}
/* 3.8 错误追溯表（内嵌深色高对比 C / 汇编代码块） */
.md-typeset table.trace-table {
  width: 100%;
  table-layout: fixed;
  border-collapse: separate;
  border-spacing: 0;
  border: 0.05rem solid var(--md-typeset-table-color);
  border-radius: var(--code-radius);
  overflow: hidden;
  font-size: 0.92em;
  margin: 1.1em 0 1.6em;
}
.md-typeset table.trace-table th {
  background-color: var(--table-head-bg);
  font-weight: 500;
  padding: 0.55em 0.72em;
  text-align: left;
  border-bottom: 0.05rem solid var(--md-typeset-table-color);
}
.md-typeset table.trace-table td {
  padding: 0.55em 0.55em;
  vertical-align: middle;
  border-bottom: 0.05rem solid var(--md-typeset-table-color);
}
.md-typeset table.trace-table tbody tr:last-child td {
  border-bottom: none;
}
.md-typeset table.trace-table tbody tr:nth-child(even) {
  background-color: var(--table-stripe-bg);
}
.md-typeset table.trace-table th.col-sample,
.md-typeset table.trace-table td.trace-sample-col { width: 13%; }
.md-typeset table.trace-table th.col-trigger,
.md-typeset table.trace-table td.trace-trigger { width: 18%; }
.md-typeset table.trace-table th.col-c,
.md-typeset table.trace-table td.trace-code-c { width: 22%; }
.md-typeset table.trace-table th.col-asm,
.md-typeset table.trace-table td.trace-code-asm { width: 22%; }
.md-typeset table.trace-table th.col-why,
.md-typeset table.trace-table td.trace-reason { width: 25%; }
.md-typeset table.trace-table td.trace-reason > p {
  margin: 0;
  line-height: 1.48;
}
.md-typeset table.trace-table .trace-sample {
  font-family: var(--md-code-font-family);
  font-weight: 600;
  font-size: 0.88em;
  white-space: nowrap;
}
.md-typeset table.trace-table .trace-badge {
  display: inline-block;
  font-family: var(--md-code-font-family);
  font-size: 0.76em;
  padding: 0.12em 0.48em;
  border-radius: 0.22rem;
  margin-bottom: 0.42em;
  font-weight: 500;
}
.md-typeset table.trace-table .trace-badge.behav {
  background-color: rgba(217, 119, 6, 0.14);
  color: #b45309;
  border: 1px solid rgba(217, 119, 6, 0.32);
}
.md-typeset table.trace-table .trace-badge.exec {
  background-color: rgba(220, 38, 38, 0.13);
  color: #b91c1c;
  border: 1px solid rgba(220, 38, 38, 0.32);
}
.md-typeset table.trace-table .trace-badge.comp {
  background-color: rgba(124, 58, 237, 0.13);
  color: #6d28d9;
  border: 1px solid rgba(124, 58, 237, 0.32);
}
[data-md-color-scheme="slate"] .md-typeset table.trace-table .trace-badge.behav {
  color: #fbbf24;
}
[data-md-color-scheme="slate"] .md-typeset table.trace-table .trace-badge.exec {
  color: #f87171;
}
[data-md-color-scheme="slate"] .md-typeset table.trace-table .trace-badge.comp {
  color: #c4b5fd;
}
.md-typeset table.trace-table .trace-io {
  font-size: 0.85em;
  line-height: 1.48;
  color: var(--md-default-fg-color--light);
}
.md-typeset table.trace-table .code-pane {
  box-shadow: 0 0.1rem 0.3rem rgba(0, 0, 0, 0.16);
}
.md-typeset table.trace-table .code-pane .pane-head {
  padding: 0.25em 0.6em;
  font-size: 0.74em;
}
.md-typeset table.trace-table .code-pane pre > code {
  font-size: 0.66em !important;
  line-height: 1.44 !important;
  padding: 0.5em 0.62em !important;
}
@media print {
  .md-typeset table.trace-table {
    break-inside: auto !important;
    page-break-inside: auto !important;
  }
  .md-typeset table.trace-table tr {
    break-inside: avoid;
    page-break-inside: avoid;
  }
}
</style>

# 大语言模型反编译能力探究

<br><br><br>

在 Project 1 中，我们从“正向编译”的视角观察了高级语言的函数调用、栈帧布局与控制流如何被编译器降维映射为底层汇编。本次实验则反其道而行之（From Binary Back to Source），考察大语言模型（LLM）能否完成编译器的逆映射 —— 将低级 x86-64 汇编代码反编译为可读、可重新编译且行为等价的高级语言源码（反编译的目标是生成行为等价，即 functional-equivalent 的代码，不要求 code-structure 角度的完全相似）。 

实验采用严格的控制变量法，以下是不变量：

1. 固定源语言为 C 语言（C17 标准），比较基础且简洁；
2. 固定待测模型为 qwen3-coder-flash-2025-07-28，该模型在阿里百炼平台上可以获取 API 进行调用。虽然该模型非当前最前沿的，但其针对编程任务做了专门优化（定位就是代码生成模型），所以测试该模型得到的结果还是相对有说服力的；
3. 遵循 Linux 平台下的 System V AMD64 ABI;
4. 统一以 [Compiler Explorer](https://godbolt.org/) 上的 x86-64 gcc 16.2 作为汇编生成与候选代码重测平台；
5. 提示词统一：

!!! note "测试时的 Prompt"
    Translate the supplied x86-64 System V Intel-syntax assembly into C17. Return only C source that implements the given function prototype and preserves its behavior. Keep the function name and parameter types. Treat any data tables as part of the assembly. The answer may include standard C headers and static helpers. Do not include a main function, inline assembly, or any testing code. The function must compute its return value without external I/O.

    Function prototype<br>{signature};

    Assembly<br>{assembly}




关于变量，我主要围绕**不同源码控制流结构**（loop、conditional、switch）与**不同编译器优化等级**（-O0、-O1、-O2、-O3）两个自变量，尝试去探究以下问题：

1. **不同代码结构在反编译后语义功能的保留度是否一致？比如**各类循环（loop）、多级嵌套条件（conditional）、稠密或稀疏多分支（switch）经编译后，哪类结构最容易被模型准确还原，哪类结构最容易丢失语义。
2. **编译器优化等级如何改变汇编形态并影响反编译质量？**从 -O0 到 -O3，模型的反编译成功率是否随优化强度单调递减，还是在特定优化阶段出现低谷（有点反常）。
3. **LLM 反编译结果差在语法上还是差在语义上？**在忽略编译期 warning、仅关注编译期 error 与测试样例运行正确性的前提下，模型失败样本究竟卡在语法编译，还是卡在逻辑与运行时行为。
4. **编译器的哪些底层变换会系统性地诱发 AI 的反编译错误？**比如某些特殊的汇编指令，以及特殊的编译优化手段。

------

<br><br>

## 一、实验设计与 Benchmark 构建

### 1.1 实验环境与控制变量

整套实验通过脚本（prepare.py、verify.py、run_experiment.py），使用百炼 API 与 Compiler Explorer API 自动完成，主要配置如下：

| **配置项** | **参数设置** |
| :--- | :--- |
| **模型与解码参数** | qwen3-coder-flash-2025-07-28，temperature = 0，max_tokens = 2048 |
| **目标编译器与 ABI** | Compiler Explorer x86-64 gcc 16.2，System V AMD64 ABI |
| **汇编生成的编译选项** | `-std=c17 -march=x86-64 -Wall -Wextra -Werror` + -O0 / -O1 / -O2 / -O3 |
| **候选代码的回测选项** | `-std=c17 -march=x86-64 -O0 -Wno-error`（忽略 warning，仅检查编译 error 与测试运行结果） |
| **实验样本规模** | 3 类代码结构（各 12 个函数）* 4 级优化等级 = 144 个测试样本 |

其中，-O0 $\sim$ -O3 仅用于生成输入给模型的汇编文本；模型输出的候选 C 代码统一在 -O0 -Wno-error 下与测试驱动拼接编译并在线运行。每次请求仅向模型提供目标函数原型与单份 .asm 汇编（要求只返回行为等价的 C17 函数实现，禁止内联汇编与外部 I/O 等变化），不会告知优化级别。

------

<br>

### 1.2 Benchmark 数据集

36 个 C17 函数均以 target 作为唯一入口函数名，避免函数名本身泄露语义（如 filtered_sum 或 binary_search 这类名称一旦出现在符号表中，LLM 往往直接按名字猜算法而非真正阅读汇编，本身我们的测试函数都比较简单，极容易根据名字确定函数逻辑）。按控制流结构划分为三组：

| **分组** | **函数原型** | **主要测试的代码写法（每组 12 个函数）** |
| :--- | :--- | :--- |
| **循环( loop )** | `int target( const int* values, int count, int k )` | 单层遍历求和、break 提前退出、逆向遍历、变步长循环（即 i += k 的跨步遍历）、`do-while` 循环、首尾双指针、双层嵌套循环，以及可被 -O3 向量化的简单归约循环（这个比较抽象） |
| **条件( conditional )** | `int target( int x, int y, int z )` | 多级 `if - else if` 区间判断、多层嵌套 `if`、提前 `return`、`&& / ||` 短路求值（如防除零判断）、按位与条件判断、有符号与无符号整数混合比较 |
| **多分支( switch )** | `int target( int x, int y, int z )` | 连续 case（分别测试赋固定常量和计算表达式）、稀疏 case、含负数的 case、不带 break 的贯穿（fall through）、多个 case 共用分支、嵌套 switch、switch 后接公共计算 |

循环组输入一个整型数组（长度 $0 \sim 64$）和参数 k，条件组与多分支组直接输入三个 int 参数，数据范围均在 `[-100, 100]` 内。每个函数准备了 43 $\sim$ 51 组测试样例（包含边界值和固定随机种子生成的常规样例，36 个函数共 1,688 组，使用 AI 生成测试样例的效率很高），事先已用 GCC 在 -O0 $\sim$ -O3 下核对过原函数的输出完全一致。

回测时，根据候选代码的编译和运行情况分为四种结果：

- **passed**：编译通过，且该函数的全部测试样例返回值都与原函数一致；
- **behavior_failed**：编译通过也能正常跑完，但至少有一组测试样例返回值不对；
- **execution_failed**：编译通过，但运行时直接崩溃（如 `SIGSEGV` 段错误）或超过 20 秒超时（死循环被 `SIGKILL` 终止）；
- **compile_failed**：出现编译期 error，无法生成可执行程序。

------

<br><br>

## 二、整体测试结果与主要规律

### 2.1 测试结果统计

144 个样本跑完后，`qwen3-coder-flash-2025-07-28` 的整体结果分布如下：

<figure markdown id="fig-dsmem">
  ![144 样例反编译结果统计](graphs_p2/result.svg){ width="900" }
  <figcaption>144 样例反编译结果统计</figcaption>
</figure>


上图从三个角度汇总了 144 个样本的测试结果：子图 (a) 对比各优化等级下的编译通过率（Compile）与行为通过率（Behavior）；子图 (b) 按 Loop、Conditional、Switch 展开各结构的行为通过率；子图 (c) 给出全部样本的四类结果计数，分别对应 1.2 节中的 `passed`（Passed，37 例）、`behavior_failed`（Wrong return，100 例）、`execution_failed`（Run failure，6 例）与 `compile_failed`（Compile error，1 例）。对应的具体样本数如下表：

| **优化等级** | **编译通过(Compile)** | **行为通过(Behavior)** | **Loop** | **Conditional** | **Switch** | **失败细分(Wrong / Run / Compile)** |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **-O0** | 36 / 36 (100.0%) | **16 / 36 (44.4%)** | 6 / 12 (50.0%) | 4 / 12 (33.3%) | 6 / 12 (50.0%) | 20 / 0 / 0 |
| **-O1** | 36 / 36 (100.0%) | **4 / 36 (11.1%)** | 3 / 12 (25.0%) | 0 / 12 (0.0%) | 1 / 12 (8.3%) | 31 / 1 / 0 |
| **-O2** | 36 / 36 (100.0%) | **9 / 36 (25.0%)** | 6 / 12 (50.0%) | 1 / 12 (8.3%) | 2 / 12 (16.7%) | 24 / 3 / 0 |
| **-O3** | 35 / 36 (97.2%) | **8 / 36 (22.2%)** | 6 / 12 (50.0%) | 1 / 12 (8.3%) | 1 / 12 (8.3%) | 25 / 2 / 1 |
| **合计 (All)** | **143 / 144 (99.3%)** | **37 / 144 (25.7%)** | **21 / 48 (43.8%)** | **6 / 48 (12.5%)** | **10 / 48 (20.8%)** | **100 / 6 / 1** |

其中 6 例 Run failure 包含 1 例死循环超时（-O1 下的 loop_07_first_equal_pair，退出码 143）和 5 例段错误 `SIGSEGV`（-O2 下的 switch_02/09/10 及 -O3 下的 switch_02/09，退出码 139）；唯一 1 例 Compile error 为 loop_12_squared_distance/O3. 

如果再把**同一个函数**在四个优化等级下的结果横向配对对比（分数表示“通过样例数/总样例数”这个比值），可以看到图 (a)(b) 背后几种典型的单函数变化情况：

<table class="paired-table">
  <thead>
    <tr>
      <th><strong>单函数变化情况</strong></th>
      <th><strong>代表函数</strong></th>
      <th class="num"><strong>-O0</strong></th>
      <th class="num"><strong>-O1</strong></th>
      <th class="num"><strong>-O2</strong></th>
      <th class="num"><strong>-O3</strong></th>
      <th><strong>简要原因</strong></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="grp-name" rowspan="2">仅 -O0 通过，<br>优化后均失败</td>
      <td class="fn-cell">conditional_07_masked_gate</td>
      <td class="num">Passed</td>
      <td class="num">2/47</td>
      <td class="num">16/47</td>
      <td class="num">12/47</td>
      <td class="grp-reason" rowspan="2">开启优化后栈帧消失、分支合并，模型弄混了跳转方向或中间状态</td>
    </tr>
    <tr>
      <td class="fn-cell">switch_11_two_dispatches</td>
      <td class="num">Passed</td>
      <td class="num">0/48</td>
      <td class="num">0/48</td>
      <td class="num">0/48</td>
    </tr>
  </tbody>
  <tbody>
    <tr>
      <td class="grp-name" rowspan="4">只有 -O1 失败，<br>其余全过</td>
      <td class="fn-cell">conditional_01_interval_score</td>
      <td class="num">Passed</td>
      <td class="num">25/47</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
      <td class="grp-reason" rowspan="4">4 个函数在 -O0、-O2、-O3 下全部正确，偏偏在 -O1 下写反条件或弄错变量</td>
    </tr>
    <tr>
      <td class="fn-cell">loop_03_reverse_weight</td>
      <td class="num">Passed</td>
      <td class="num">8/43</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
    </tr>
    <tr>
      <td class="fn-cell">loop_09_skip_run</td>
      <td class="num">Passed</td>
      <td class="num">40/45</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
    </tr>
    <tr>
      <td class="fn-cell">loop_11_stride_sum</td>
      <td class="num">Passed</td>
      <td class="num">34/46</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
    </tr>
  </tbody>
  <tbody>
    <tr>
      <td class="grp-name" rowspan="2">-O0 失败，<br>优化后反而全过</td>
      <td class="fn-cell">switch_05_grouped_cases</td>
      <td class="num">38/51</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
      <td class="grp-reason" rowspan="2">-O0 生成了很长的连续 cmp/je 链，模型跟丢了分支；优化成紧凑位掩码后反而容易直译</td>
    </tr>
    <tr>
      <td class="fn-cell">loop_02_longest_streak</td>
      <td class="num">7/45</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
    </tr>
  </tbody>
  <tbody>
    <tr>
      <td class="grp-name" rowspan="2">高优化等级出现<br>运行/编译失败</td>
      <td class="fn-cell">switch_02_dense_dispatch</td>
      <td class="num">47/50</td>
      <td class="num">21/50</td>
      <td class="num">Run failure</td>
      <td class="num">Run failure</td>
      <td class="grp-reason" rowspan="2">-O2 生成跳转表后无符号检查译错导致负下标越界；-O3 向量化后引入了不兼容的指令集函数</td>
    </tr>
    <tr>
      <td class="fn-cell">loop_12_squared_distance</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
      <td class="num">Passed</td>
      <td class="num">Compile error</td>
    </tr>
  </tbody>
</table>

------

<br>

### 2.2 整体规律

结合上面的统计表，这批实验结果主要反映出四点规律：

1. **生成代码的 C 语法基本没问题，错误几乎都出在语义逻辑上**。99.3% 的编译通过率说明模型很熟悉 C 语法和基本的汇编指令格式，不会写出明显的语法错误。但反编译只要有一处边界差 1、条件写反，或者漏看无符号比较，编译依然能过，跑测试样例时就会大量出错（69.4% 都是 **behavior_failed**）. 
2. **优化等级与准确率不是单调递减关系，-O1 反而是准确率最低点**。-O0 通过率最高（44.4%）很容易理解，因为未优化时局部变量都老老实实放在 `[rbp-...]` 栈槽里，控制流也和源代码基本一致。比较意外的是 -O1 的通过率只有 11.1%（36 个只过了 4 个），比 -O2（25.0%）和 -O3（22.2%）低了一半以上，有 4 个函数在 -O0、-O2、-O3 都全对，唯独 -O1 错了。对比汇编可以发现，-O1 刚好卡在一个“半优化”位置：它已经去掉了栈帧、开始频繁复用寄存器并用 **cmov** 消除短分支，但又没有像 -O2 那样对基本块和指令顺序做彻底的整理（例如 switch_05_grouped_cases 在 -O0 下是 30 多行零散的 `cmp/je` 判断，模型漏掉了几个分支；开启优化后 GCC 把多标签匹配压成了 `1LL << ( x + 8 )` 的三次位掩码 `test`，生成代码在 -O1、-O2、-O3 下都通过了现有的返回值测试，不过 UBSan 复测发现了负移位问题（见 3.2 节））。到了 -O3，因为增加了循环展开和 SIMD 向量化（平均输出长度涨到 226.3 tokens），复杂度上来以后通过率又小幅降到了 22.2%. 
3. **三种结构里，loop 最稳定（43.8%），switch 次之（20.8%），conditional 最低（12.5%）**. 循环结构有比较固定的计数器更新、数组寻址 `[rdi+rax*4]` 和有条件跳转，优化后骨架还在，因此在 -O2 和 -O3 下依然能保持 50.0% 的通过率。switch 在 -O0 下也有 50.0%，但开启优化被改造成跳转表、常量查找表或合并公共尾块之后，通过率掉到 8.3% $\sim$ 16.7%，而且集中了 5 例段错误和多例“0 样例通过”的情况。conditional 看似只是简单的标量 `if-else`，实际通过率最低（-O1 下甚至是 0/12，有点太惨），因为多层条件判断最容易被编译器用 **cmov**、**setcc** 和布尔拆分改写成没有明显分支跳转的指令流，模型只要在其中一层弄反条件，后面的分支就全乱了。
4. **模型出错的共性原因：显式控制流变成了隐式的数据流或标志位约定**。这种把控制流消除，转化为数据流的方法其实是 Intel 为了消除跳转指令分支预测错误的 penalty 而产生的优化手段。只要汇编还保持“比较—跳转—独立语句块”的一对一结构，模型还原得都不错；一旦编译器用 **cmov** 把分支变成寄存器条件覆盖、用无符号 `ja` 一次检查正负两边边界，或者靠标志位区分同一个寄存器的有符号/无符号含义，模型仅凭上下文表面模式去硬套 C 语句，就很容易出错。

------

<br><br>

## 三、常见错误类型与具体案例分析

下面把实验中失败的 107 个样本按出错原因归纳为七类，每一类都选取实际样本作为辅助的证明，将**参考 C 源码、GCC 16.2 汇编片段、AI 反编译代码**并排放在一起对比（高亮行标出了对应的关键指令与出错代码），结合具体的失败输入分析模型错在哪里、为什么会错。

### 3.1 条件传送指令 `cmov` 导致的分支结果写反

从 -O1 开始，GCC 经常把简单的双分支 `if-else` 改写成无分支（branchless）形式：先把两个分支的结果分别算出来放进两个寄存器，再用 `cmovcc dst, src` 按条件决定要不要用 src 覆盖 dst. 如果条件不满足，dst 就保留原来的默认值。这消除了分支预测时 CPU 猜错路径的开销，保证 CPU 一直沿着一条指令流做下去即可，即消除了 Control Hazard 但未消除 Data hazard. 

conditional 组在 -O1 下通过率为 0/12，最常见的错误就是把 **cmov** 的“原默认值”和“条件成立时的覆盖值”弄反了。一个典型的例子是 conditional_01_interval_score/O1（这个函数在 -O0、-O2、-O3 下均 47/47 全部通过，唯独 -O1 只过了 25/47 大约一半）：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">conditional_01.c</span></div>

```c hl_lines="2 3 4 5 6"
int target( int x, int y, int z ){
  if( x < 0 ){
    if( x < -10 ){
      return y - z;
    }
    return y + z;
  }
  if( x < 10 ){
    if( y == z ){
      return x - y;
    }
    return x + y - z;
  }
  return 2 * x - y + z;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O1 汇编</span><span class="pane-file">O1.asm</span></div>

```nasm hl_lines="7 8 9 10 11 12"
target:
  test  edi, edi
  js    .L7         ; x < 0
  cmp   edi, 9
  jg    .L5
  ...               ; 0..9 分支
.L7:
  mov   eax, esi    ; y
  sub   eax, edx    ; y - z (默认)
  add   esi, edx    ; y + z (覆盖)
  cmp   edi, -11
  cmovg eax, esi    ; x > -11 覆盖
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O1/candidate.c</span></div>

```c hl_lines="3 4 5 6 7"
int target( int x, int y, int z ){
  if( x < 0 ){
    if( x > - 11 ){
      return y - z;
    }else{
      return y + z;
    }
  }else if( x <= 9 ){
    int temp = x - y;
    x += y; x -= z;
    if( y != z ){ return x; }
    return temp;
  }
  return x + x - y + z;
}
```

</div>
</div>

按 System V AMD64 ABI，参数 x、y、z 分别由 EDI、ESI、EDX 传入。当 x < 0 时，`test edi, edi` 使符号标志 SF 置 1，`js .L7` 跳到 `.L7` 块。这里 GCC 先执行 `mov eax, esi; sub eax, edx` 把 `y - z` 放进返回值寄存器 EAX，再执行 `add esi, edx` 把 `y + z` 算在 ESI 里；随后把源代码的 x >= -10 转换成整数边界 `cmp edi, -11`，接着执行 `cmovg eax, esi`. 也就是说，当 x > -11（即 $-10 \le x < 0$）时，ESI 覆盖 EAX，函数返回 `y + z`；当 x <= -11 时不覆盖，返回原先算好的 `y - z`. 

对照右栏 candidate.c 可以看到，AI 在同一个函数的 x <= 9 分支里其实把 `cmovne eax, edi` 还原对了，因为在那里它先定义了 `int temp = x - y;`，顺着指令一步步更新变量；但在 `.L7` 分支里，它想直接合并成 `if( x > -11 ) return ...; else return ...;`。可能因为汇编里先算了 `y - z` 并放进了 EAX，模型顺手就把 x > -11 成立的分支和第一个表达式 `y - z` 绑在了一起，导致两个返回值正好写反。用第一组失败样例 [-11, -1, 1] 代入验证：原函数满足 -11 < -10，返回 `-1 - 1 = -2`；AI 的代码因为 -11 > -11 为假走到 `else`，返回了 `-1 + 1 = 0`. 

顺便对比一下同一个函数为什么在 -O2 下反而通过。O2.asm 的 .L8 对应 x < 0 的分支。GCC 把计算顺序微调成了先执行 `add esi, edx`，再执行 `sub eax, edx`. 两份代码的对应片段如下：

<div class="code-compare" markdown="1" style="--code-pane-count: 2;">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O2 汇编</span><span class="pane-file">O2.asm</span></div>

```nasm hl_lines="3 4 5 6"
.L8:
  mov   eax, esi
  add   esi, edx
  sub   eax, edx
  cmp   edi, -11
  cmovg eax, esi
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O2/candidate.c</span></div>

```c hl_lines="2 3 4 5"
    int temp = y;
    y += z;
    temp -= z;
    if( x > - 11 ){
      temp = y;
    }
    return temp;
```

</div>
</div>

这里 AI 先用 temp 保存原来的 y，再分别算出 y + z 和 y - z. 只有 x > -11 时，才像 cmovg 一样把 y + z 覆盖到 temp 上。条件不成立时就返回原先的 y - z，避开了 -O1 版本里把两个返回值写反的问题。这份代码在 -O2 下通过了全部 47 组样例。

------

<br>

### 3.2 跳转表边界检查的无符号 ja 误译与段错误

实验中一共有 6 例运行时崩溃（execution_failed），其中 5 例都集中在 switch 组的 -O2 和 -O3（switch_02/O2, O3、switch_09/O2, O3、switch_10/O2），死因全部是 `SIGSEGV` 段错误（退出码 139）. 把这 5 份代码放在一起看，错误原因完全相同：都是对跳转表（Jump Table）前面的**无符号边界检查 ja** 理解错了。

当 `switch( x )` 的 case 覆盖一段连续整数 $[L, R]$ 时，编译器不需要写 x < L 和 x > R 两次有符号比较，而是先算 $u = x - L$，再做一次无符号比较。因为在补码表示下，如果 $x < L$，相减得到的负数当成无符号数看时最高位为 1（数值 $\ge 2^{31}$），必然大于 $R - L$. 所以汇编里只需要一条 `cmp reg, R-L` 配合**无符号大于跳转 `ja default_label`**（检查 CF == 0 && ZF == 0），就能同时挡住小于下界和大于上界的输入。

模型能够认出跳转表并用 GCC 的标签取址扩展语法 `goto *jump_table[x]` 还原出来，但它每次都把 ja 直接按参数 int x 的有符号类型翻成了 if (x > R - L). 以 switch_02_dense_dispatch/O2 为例：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">switch_02.c</span></div>

```c hl_lines="2 8"
int target( int x, int y, int z ){
  switch( x ){
    case 0: return y + 3 * z;
    case 1: return z - y - 4;
    case 2: return 2 * y + z + 1;
    /* case 3 .. 6 略 */
    case 7: return 9 * y - z + 3;
    default: return y + z;
  }
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O2 汇编</span><span class="pane-file">O2.asm</span></div>

```nasm hl_lines="2 3 4 5"
target:
  cmp   edi, 7
  ja    .L2       ; 无符号 > 7
  mov   edi, edi  ; 零扩展 RDI
  jmp   [QWORD PTR .L4[0+rdi*8]]
.L4:
  .quad .L11      ; case 0
  .quad .L10      ; case 1
  ...             ; case 2..7
.L2:
  lea   eax, [rsi+rdx]
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O2/candidate.c</span></div>

```c hl_lines="2 3 4 8"
int target( int x, int y, int z ){
  if( x > 7 ){    // 漏掉了 x < 0
    return y + z;
  }
  static void* jump_table[ ] = {
    &&L11, &&L10, &&L9, &&L8,
    &&L7,  &&L6,  &&L5, &&L3 };
  goto *jump_table[ x ];
L11: return z + z * 2 + y;
L10: return ( z - y ) - 4;
  /* L9 .. L3 略 */
}
```

</div>
</div>

当测试集的第一组边界输入 [-1, 4, 3] 传进来时，EDI 为 0xFFFFFFFF. 在汇编中，`cmp edi, 7` 按无符号比较 $4294967295 > 7$，`ja .L2` 跳转到 default 分支正常返回 `4 + 3 = 7`（后面那句 `mov edi, edi` 也是在确认了 0 <= edi <= 7 之后才安全地把 EDI 零扩展成 64 位 RDI 去查表）。而 AI 写的是有符号比较 if( x > 7 )，传入 x = -1 时条件为假，程序继续往下执行 `goto *jump_table[ -1 ]`，从静态数组起始地址往前读 8 个字节的非法内存当作代码地址跳过去，触发 `SIGSEGV`. 

在带负数区间的 switch_09_negative_range/O2（case -6 $\sim$ case 1）中也是完全一样的过程：GCC 生成了 `add edi, 6; cmp edi, 7; ja .L2`，先把区间平移到 [0, 7] 再做无符号检查；AI 翻成了 `x += 6; if( x > 7 ) ...; goto *jump_table[ x ];`，遇到测试输入 x = -7 时加 6 变成 -1，同样越界崩溃。

另外还有一个同样漏掉无符号边界检查的变体 switch_01_dense_values/O2（通过 37/50）. 这个函数的每个 case 都只给 score 赋一个固定常数，所以 GCC 在 -O2 下用只读常量表 CSWTCH.1 取值。AI 把这张表写成了局部数组，判断下标时却只检查了 x <= 7. 三份代码对比如下：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">switch_01_dense_values.c</span></div>

```c hl_lines="12 14"
int target( int x, int y, int z ){
  int score;
  switch( x ){
    case 0: score = 17; break;
    case 1: score = - 8; break;
    case 2: score = 29; break;
    case 3: score = 3; break;
    case 4: score = - 21; break;
    case 5: score = 14; break;
    case 6: score = 0; break;
    case 7: score = 47; break;
    default: score = - 4; break;
  }
  return score + y - z;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O2 汇编</span><span class="pane-file">O2.asm</span></div>

```nasm hl_lines="2 3 4 6 11"
"target":
  mov eax, -4
  cmp edi, 7
  ja  .L2
  mov edi, edi
  mov eax, DWORD PTR "CSWTCH.1"[0+rdi*4]
.L2:
  add eax, esi
  sub eax, edx
  ret
"CSWTCH.1":
  .long  17,  -8
  .long  29,   3
  .long -21,  14
  .long   0,  47
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O2/candidate.c</span></div>

```c hl_lines="6 7 8"
int target( int x, int y, int z ){
  int switch_table[ 8 ] = {
    17, - 8, 29, 3,
    - 21, 14, 0, 47
  };
  int result = - 4;
  if( x <= 7 ){
    result = switch_table[ x ];
  }
  result += y;
  result -= z;
  return result;
}
```

</div>
</div>

用第一组失败输入 [-1, 4, 3] 来看，汇编里的 `cmp edi, 7; ja .L2` 会让 x = -1 走默认路径，保留 EAX 中的 -4，再加 y 减 z，得到 −4 + 4 − 3 = −3. AI 写的是有符号比较，-1 满足 x <= 7，于是继续执行 `switch_table[ -1 ]`. 这个负下标访问在 C 里属于未定义行为。本次回测实际返回了 0，因此这份候选记为 behavior_failed. 

漏掉无符号边界检查，有时也会藏在通过样例的代码里。我们给通过全部样例的 37 份候选加上 `-fsanitize=undefined -fno-sanitize-recover=undefined` 重新编译，再跑同一组样例。UBSan（Undefined Behavior Sanitizer）会在执行到它能识别的未定义行为时给出诊断。复测中有 3 份报错，都来自 switch_05_grouped_cases 在 -O1、-O2、-O3 下的候选。报错如下：

```text
-O1/-O2/-O3
/app/example.c:27:16: runtime error: shift exponent -4 is negative
```

/app/example.c 是 Compiler Explorer 编译候选 C 和测试驱动时使用的临时文件，报错行号对应这份合并后的源码。下面以 -O2 为例，只摘出和报错相关的代码：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">switch_05_grouped_cases.c</span></div>

```c hl_lines="4 5"
int target( int x, int y, int z ){
  switch( x ){
    /* 省略各 case，标签范围为 -8 到 17 */
    default:
      return y + z;
  }
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O2 汇编</span><span class="pane-file">O2.asm</span></div>

```nasm hl_lines="2 5 6 8 10 11"
"target":
  lea     ecx, [rdi+8]
  mov     r8d, esi
  mov     esi, edx
  cmp     ecx, 25
  ja      .L2
  mov     edx, 1
  sal     rdx, cl
  ; 后续位掩码判断和各 case 分支略
.L2:
  lea     eax, [r8+rsi]
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O2/candidate.c</span></div>

```c hl_lines="2 6 7 10"
int target( int x, int y, int z ){
  int ecx = x + 8;
  int r8d = y;
  int esi = z;

  if( ecx > 25 ){
    return r8d + esi;
  }

  long long edx = 1LL << ecx;
  /* 后续位掩码判断和返回略 */
}
```

</div>
</div>

原函数的 case 标签最小是 -8，最大是 17. GCC 给 x 加上 8，把这一段从 [-8, 17] 平移到 [0, 25]. 平移后的值用作位编号，例如 case -8 对应第 0 位，case 17 对应第 25 位。汇编先执行 `cmp ecx, 25; ja .L2`，按无符号数比较这个编号，确认范围后才执行移位。把测试输入 [-12, -40, 90] 代进去，x + 8 得到 -4. 在原汇编里，按 32 位无符号数解释的 -4 是 4294967292，大于 25，所以 ja 跳到默认分支，直接返回 y + z = -40 + 90 = 50. 模型生成的 C 把平移结果存在有符号的 int ecx 里，判断 ecx > 25 时，-4 大于 25 为假，于是继续执行 1LL << -4，触发负移位的未定义行为，但恰好返回了正确的值，这个只有在 UBSan 的检测中才发现。

普通回测在这次执行中仍然得到了期望值 50，因此主表把它记为通过。开启运行时检查后，UBSan 在执行移位时报出 shift exponent -4 is negative. 这次测试表明，返回值恰好正确的候选也可能在执行过程中触发未定义行为。

------

<br>

### 3.3 条件跳转取反错误

C 语言里的 `if( cond ){ S; }` 是“条件成立时执行 S”，但编译成顺序排列的汇编指令后，紧挨着比较指令下方的就是 S 的代码，所以汇编的写法通常是“**如果 `cond` 不成立，就跳过 S**”. 再加上编译器有时会把 cmp 的两个操作数反过来放，模型在把汇编还原回 if 语句时，很容易忘了对跳转条件取反，直接把“跳过条件”当成“进入条件”写进括号里。

这种错误在未优化的 -O0 下也多次出现。例如 loop_01_filtered_sum/O0（44 组样例只过了 5 组空数组或全不满足条件的特殊情况）：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">loop_01.c</span></div>

```c hl_lines="5 6 7"
int target( const int* values,
            int count, int k ){
  int total = 0;
  for( int i = 0; i < count; ++i ){
    if( values[ i ] > k ){
      total += values[ i ];
    }
  }
  return total;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O0 汇编</span><span class="pane-file">O0.asm</span></div>

```nasm hl_lines="8 9"
target:
  ...
  mov [rbp-24], rdi ; values
  mov [rbp-28], esi ; count
  mov [rbp-32], edx ; k
.L4:
  mov eax, DWORD PTR [rax]
  cmp DWORD PTR [rbp-32], eax
  jge .L3           ; k >= v[i] 跳过
  add DWORD PTR [rbp-4], eax
.L3:
  add DWORD PTR [rbp-8], 1
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O0/candidate.c</span></div>

```c hl_lines="5 6 7"
int target( const int* values,
            int count, int k ){
  int sum = 0;
  for( int i = 0; i < count; ++ i ){
    if( k >= values[ i ] ){
      sum += values[ i ];
    }
  }
  return sum;
}
```

</div>
</div>

源码的条件是 values[ i ] > k. 在 O0.asm 第 16 $\sim$ 18 行，GCC 把 `values[ i ]` 读到 EAX 后，拿栈上的 `[rbp-32]`（参数 k）作为左操作数执行 `cmp DWORD PTR [rbp-32], eax`，再用 `jge .L3` 在 k >= values[ i ] 时直接跳到 .L3（++i），跳过中间的加法。模型正确认出了 `[rbp-32]` 是 k、EAX 是 values[ i ]，但它看到 `jge` 就直接写出了 `if( k >= values[ i ] ){ sum += values[ i ]; }`，条件完全反了。比如输入样例 values = [ 5 ], k = 5 时，原函数 5 > 5 不成立返回 `0`，AI 代码因为 5 >= 5 成立返回了 5. 而且在这个测试的 -O0、-O1、-O2 三个版本里，模型都犯了同一个错误。

类似的条件取反还出现在其他几种场景里：

- **位测试指令 test**：在 conditional_07_masked_gate/O1（2/47 通过）中，`test al, 4` 检查 common 的第 2 位（从第 0 位起）。这一位为 0 时，`je .L2` 跳过源码的第一个 if 块。这一位为 1 时，执行紧跟在跳转指令后面的代码。模型把跳到 .L2 的条件写进了 if，但把顺序执行的代码放进了这个 if 块。输入 [4, 4, 0] 时，这一位为 1，原函数执行 x + y 返回 8，模型进入 else 分支执行 edx - edi，返回 -4. 分支完全相反。 

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">conditional_07_masked_gate.c</span></div>

```c hl_lines="2 4 9"
unsigned int common = ( unsigned int ) x 
  & ( unsigned int ) y;
if( ( common & 4u ) != 0u ){
    return x + y;
}
return z - x;
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O1 汇编</span><span class="pane-file">O1.asm</span></div>

```nasm hl_lines="3 4 7 10"
  mov   eax, edi
  and   eax, esi
  test  al, 4
  je    .L2
  lea   eax, [rdi+rsi]
  ret
.L2:
  mov   eax, edx
  sub   eax, edi
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O1/candidate.c</span></div>

```c hl_lines="4 6 9"
int eax = x;
int edx = z, edi = x, esi = y;
eax &= esi;
if( ( eax & 4 ) == 0 ){
  return edi + esi;
}else{
  return edx - edi;
}
```

</div>
</div>

- **do-while 循环回边**：在 loop_09_skip_run/O1（40/45 通过，只有 -O1 出错）中，`je .L8` 在当前元素等于 k 时向回跳。到达 .L8 后，GCC 把下一索引从 RCX 写入 RAX，再检查是否到达数组末尾。模型写成了 values[ offset ] != k，于是内层循环遇到等于 k 的元素就停下，遇到不等于 k 的元素反而继续。情况与上面类似。

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">loop_09_skip_run.c</span></div>

```c hl_lines="3"
do{
  ++i;
}while( i < count && 
  values[ i ] == k );
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O1 汇编</span><span class="pane-file">O1.asm</span></div>

```nasm hl_lines="2 3 8 9"
.L8:
  mov   rax, rcx
.L5:
  cmp   esi, eax
  jle   .L1
  lea   rcx, [rax+1]
  cmp   DWORD PTR [rdi+4+rax*4], edx
  je    .L8
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O1/candidate.c</span></div>

```c hl_lines="2"
int offset = i;
while( offset < count && 
  values[ offset ] != k ){
  offset++;
}
i = offset;
```

</div>
</div>

------

<br>

### 3.4 switch 公共尾块丢失与 fall through 截断

在 switch 组里，有好几个样本出现了**测试样例通过数为 0** 的情况：switch_10_shared_epilogue 在 -O1、-O3 下是 0/48，switch_04_fallthrough 在 -O2、-O3 下是 0/47，switch_11_two_dispatches 在 -O1 $\sim$ -O3 下全都是 0/48. 检查这些生成代码可以发现，模型在还原 switch 时有一个很固定的习惯：默认每个 case 算完自己的表达式就会立刻 return 或 break. 一旦原函数在 switch 后面还有一段所有分支都要汇总执行的公共计算，或者相邻 case 之间没有 break 直接往下滑落（fall through），模型在往 switch-case 结构里套的时候就会把这些连接关系切断。

先看公共尾块被整段漏掉的 switch_10_shared_epilogue/O1（0/48 通过）：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">switch_10.c</span></div>

```c hl_lines="11 12 13 14"
int target( int x, int y, int z ){
  int value;
  switch( x ){
    case 0: value = y - z; break;
    case 1: value = y + 3; break;
    case 2: value = 2 * z; break;
    case 3: value = z - y; break;
    case 4: value = z + 2 * y; break;
    default: value = y + z + 1; break;
  }
  if( value < 0 ){
    value = 1 - value;
  }
  return value + z;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O1 汇编</span><span class="pane-file">O1.asm</span></div>

```nasm hl_lines="8 9 10 11 12 13 14 17"
target:
  cmp   edi, 4
  ja    .L2
  mov   edi, edi
  jmp   [QWORD PTR .L4[0+rdi*8]]
.L8:                ; case 0
  mov   eax, esi
  sub   eax, edx    ; 直落 .L9
.L9:                ; 公共尾块
  mov   ecx, 1
  sub   ecx, eax
  test  eax, eax
  cmovs eax, ecx    ; < 0 取 1-v
  add   eax, edx    ; +z
  ret
.L7: 
  lea eax, [rsi+3]  ; case 1
  jmp   .L9         ; 跳回 .L9
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O1/candidate.c</span></div>

```c hl_lines="6 7 8 9 10 13"
int target( int x, int y, int z ){
  if( x > 4 ){
    return y + 1 + z;
  }
  switch( x ){
    case 0: return y - z;
    case 1: return y + 3;
    case 2: return z + z;
    case 3: return z - y;
    case 4: return z + y * 2;
  }
  return 0;
  // .L9 公共尾块整段丢失
}
```

</div>
</div>

在 O1.asm 中，每个 case 先算出 value 放进 EAX，然后统一汇总到第 15 $\sim$ 21 行的 `.L9` 基本块，在 `.L9` 里完成 `if( value < 0 ) value = 1 - value;` 和 `value + z` 再返回（其中 `.L8` 即 case 0 正好排在 `.L9` 上方，算完直接顺序进入 `.L9`；`.L7` 等其他分支则在末尾用 `jmp .L9` 跳过去）。但看右栏 AI 生成的代码，它把每个分支末尾的 `jmp .L9` 直接当成了函数结束返回，在每个 case 里直接 return 了刚算出来的 value，**汇编第 15 $\sim$ 20 行的 `.L9` 基本块在生成代码里完全消失了**，比较惊人。比如第一组输入 [0, 2, 4]，原函数先算 `value = 2 - 4 = -2`，经过尾块变成 `1 - ( -2 ) = 3`，再加 `z = 4` 返回 7；AI 直接返回了 -2. 因为每组输入最终都要在 `.L9` 里加上 z 或做符号翻转，漏掉 `.L9` 后 48 组测试样例一组都没对。

另一个 0/47 通过的 switch_04_fallthrough/O2 **把连续贯穿截断了**。源代码在 case 0 和 case 1 后没有 break，所以从 case 0 进入时会依次执行三个 case，直到 case 2 的 break 才退出 switch. O2.asm 中的 .L8、.L7 和 .L6 也是首尾相接，执行完前一段就顺序进入下一段。

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">switch_04_fallthrough.c</span></div>

```c hl_lines="4 7 10 14"
int value = z;
switch( x ){
  case 0:
    value += y;   /* fall through */
  case 1:
    value *= 2;   /* fall through */
  case 2:
    value -= y;
    break;
}
return value;
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O2 汇编</span><span class="pane-file">O2.asm</span></div>

```nasm hl_lines="2 4 7 8"
.L8:
  add   edx, esi  ; case 0，顺序进入 .L7
.L7:
  add   edx, edx  ; case 1，顺序进入 .L6
.L6:
  mov   eax, edx
  sub   eax, esi  ; case 2
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O2/candidate.c</span></div>

```c hl_lines="4 7 14"
switch( x ){
  case 0:
    y += z; break;
  case 1:
    y += y; break;
  case 2:
    x = y;  x -= z; 
    return x;
}
return y;
```

</div>
</div>

模型把汇编中保存在 EDX 的累加值当成了参数 y，并在 case 0 和 case 1 后各加了一个 break. 输入 [0, 4, 3] 时，原函数从 case 0 开始，依次算出 3 + 4 = 7、7 × 2 = 14、14 - 4 = 10，最终返回 10. 模型只执行了 case 0 的加法，随后退出 switch，返回 7，原回测的 47 组样例全部失败。

------

<br>

### 3.5 有符号与无符号比较指令混淆

C 语言里一个变量是有符号还是无符号，写在类型声明上（int 还是 unsigned int）；但到了汇编里，32 位寄存器 EDI、ESI 本身是不分符号的，**有符号还是无符号完全看比较之后用的是哪一套条件码**：同一句 `cmp edi, esi` 会同时设置进位标志 CF 和符号/溢出标志 SF、OF. 后面如果接 jg/jge/jl/jle/cmovg 这些指令，CPU 检查 ZF 和 SF == OF，按有符号数比较；如果接 ja/jae/jb/jbe/cmovnb 这些指令，CPU 检查 CF 和 ZF，按无符号数比较。

因为测试集给的函数原型统一是 `int target( int x, int y, int z )`，模型看到参数都是 int，在反编译时往往就不再区分汇编里用的到底是 g/l 系列还是 a/b 系列助记符，把源码里的 ( unsigned int ) 强转全丢了。conditional_08_signed_unsigned 在四个优化等级下全部失败就是这个原因，下面看它的 -O2 版本（通过 28/46）：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">conditional_08.c</span></div>

```c hl_lines="2 3 4 9 10"
int target( int x, int y, int z ){
  if( x < y ){
    if( ( unsigned int ) x
        < ( unsigned int ) y ){
      return z - x;
    }
    return x + z;
  }
  if( ( unsigned int ) x
      <= ( unsigned int ) y ){
    if( z < 0 ){ return y - z; }
    return y + z;
  }
  return y - x;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O2 汇编</span><span class="pane-file">O2.asm</span></div>

```nasm hl_lines="2 3 7 8 13 14"
target:
  cmp    edi, esi
  jge    .L2       ; 有符号 x>=y
  mov    eax, edx
  add    edx, edi  ; x + z
  sub    eax, edi  ; z - x (默认)
  cmp    edi, esi
  cmovnb eax, edx  ; 无符号 x >= y
  ret
.L2:
  mov    eax, esi
  sub    eax, edi  ; y - x
  cmp    esi, edi
  jb     .L1       ; 无符号 y < x
  ...              ; y-z / y+z
.L1: ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O2/candidate.c</span></div>

```c hl_lines="2 3 4 5 11 12 13"
int target( int x, int y, int z ){
  if( x >= y ){
    if( y > x ){   // 永远为假
      return y;
    }
    if( z >= 0 ){ return y + z; }
    return y - z;
  }else{
    int temp2 = x + z;
    int temp3 = z - x;
    if( x <= y ){  // 永远为真
      return temp2;
    }
    return temp3;
  }
}
```

</div>
</div>

在源代码里，外层先判断有符号 x < y，内层再判断无符号 ( unsigned int )x < ( unsigned int )y. 这两者并不是一回事：当 $x = -1, y = 2$ 时，有符号比较 $-1 < 2$ 成立，但转成无符号数后 0xFFFFFFFF 远大于 2. 因此 O2.asm 先用有符号 `jge .L2` 进入 x < y 分支，再用**无符号不低于传送指令 `cmovnb eax, edx`**（ nb = not below，即 CF == 0）在 ( unsigned int )x >= ( unsigned int )y 时把返回值覆盖为 x + z；同理，`.L2` 分支里的 `cmp esi, edi; jb .L1` 也是在有符号 x >= y 的前提下，用无符号低于指令 jb 检查 ( unsigned int )y < ( unsigned int )x. 

AI 把这里的 cmovnb 和 jb 全都当成了普通的有符号 int 比较，结果写出来的代码在逻辑上自相矛盾：

- 在 if( x >= y ) 分支内部，它写出了 `if( y > x ) return y;` —— 既然外层已经满足 x >= y，y > x 永远不可能成立，成了死分支；
- 在 else（即 x < y）分支内部，它又写出了 `if( x <= y ) return temp2;` —— 在 x < y 时 x <= y 恒成立，导致后面的 `return temp3`（即 z - x）永远执行不到。所以第一组正数测试样例 [1, 2, -1] 本来两个小于号都满足、应该返回 z - x = -2，AI 代码却走到 x + z 返回了 0. 这也说明模型在生成代码时只是局部拼凑条件，并没有检查前后分支之间是否存在矛盾。而且，AI 反汇编代码的第一段的变量也不太匹配。

------

<br>

### 3.6 寄存器复用与循环变量追踪失败（含死循环）

开启编译优化（栈帧优化）后，编译器可以让变量和中间结果留在寄存器里，减少对栈槽的使用，毕竟 mov 指令的开销是要低于访存指令的。也可以复用传参寄存器（RDI、RSI、RDX）和临时寄存器（RCX、R8 $\sim$ R10）轮流存放中间值，还常把数组下标访问 values[ i ] 改写成指针自增 `add rdi, 4` 加剩余次数倒计数。模型在跟踪这种寄存器变化时很容易跟丢，主要表现出三种错误：

1. **把多个参数寄存器搞混**：例如 conditional_03_sign_magnitude/O1（3/46 通过）在 `.L7` 分支里把 ESI（y）和 EDX（z）完全记反；loop_11_stride_sum/O1（34/46 通过）把步长寄存器 RDX（k）和数组长度 ESI（count）弄反，写成了 `i += count; while( i < k );`.
2. **改写循环下标起始值时算错代数关系**：例如 loop_03_reverse_weight/O1（8/43 通过，而 -O0、-O2、-O3 全过），汇编里循环寄存器 RCX 是从 count 递减到 1 的，读取 `[rdi-4+rcx*4]` 并乘上权重 `( count + 1 ) - rcx`；AI 想把它改写成更符合 C 习惯的 `for( int i = count - 1; i >= 0; i-- )`，但换算权重时写成了 `count + 1 - (count - i)`，化简完变成了 i + 1，和正确的 count - i 正好反了。
3. **漏掉循环计数寄存器的更新，直接造成死循环**：全部 144 个样本里唯一一例超时失败 loop_07_first_equal_pair/O1（运行满 20 秒被平台 `SIGKILL` 强行终止，就是这样产生的：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">loop_07.c</span></div>

```c hl_lines="3 4 5 6"
int target( const int* values,
            int count, int k ){
  for( int i = 0; i < count; ++i ){
    for( int j = i + 1;
         j < count && j - i <= k;
         ++j ){
      if( values[ i ] == values[ j ] ){
        return i * ( count + 1 ) + j;
      }
    }
  }
  return - 1;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O1 汇编</span><span class="pane-file">O1.asm</span></div>

```nasm hl_lines="9 12 13 18 26"
target:
  mov  r8d, esi        ; 剩余元素数
  mov  r9d, 0
  jmp  .L8
  ; 省略 .L10（找到相等元素后返回）
.L6:
  add  r9d, 1
  sub  r8d, 1          ; 外层每轮减 1
  add  rdi, 4
.L8:
  cmp  r8d, 1
  je   .L2             ; 只剩一个元素时退出
  mov  rax, rdi
  mov  ecx, 1
.L3:
  cmp  edx, ecx
  jl   .L6             ; j - i > k
  mov  r10d, DWORD PTR [rax+4]
  cmp  DWORD PTR [rdi], r10d
  je   .L10
  add  ecx, 1
  add  rax, 4
  cmp  ecx, r8d
  jne  .L3
  jmp  .L6             ; 内层扫描结束
.L2:
  mov  eax, -1
  ret
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O1/candidate.c</span></div>

```c hl_lines="6 13 14 15"
int target( const int* values,
            int count, int k ){
  if( count <= 0 ){ return - 1; }
  int i = 0, j = 0;
  // count 未递减 -> 死循环
  while( count > 1 ){
    if( values[ i ] == values[ i + 1 ] ){
      int t = ( j + 1 ) * k;
      j += t;
      return j + k * ( j + 1 );
    }
    ++i; ++j;
    if( j >= count ){
      i = 0; j = 0;
    }
  }
  return - 1;
}
```

</div>
</div>

在 O1.asm 中，GCC 把外层循环改写成了三个同步变化的寄存器：R9D 记录当前下标 `i`（每次加 1），RDI 指向当前起始元素 &values[ i ]（每次加 4 字节），R8D 初值取自 ESI（即 count），每轮外层循环结束在 `.L6` 执行 `sub r8d, 1` 记录还剩多少个元素没扫，并在 `.L8` 用 `cmp r8d, 1; je .L2` 判断是不是只剩最后一个元素了。

AI 看到开头的 `mov r8d, esi` 和后面的 `cmp r8d, 1; je .L2`，直接把 R8D 当成了固定不变的参数 count，写出了 while( count > 1 )；同时它完全没看懂双层指针移动的结构，既漏掉了 `.L6` 里的 `sub r8d, 1`（导致 count 在循环里根本没变过），又把内层跳回外层的跳转理解成了 `if( j >= count ){ i = 0; j = 0; }`。结果只要测试数组里没有相邻相等的元素（比如 [1, 5, 3, 1]），i 和 j 走到头又被清零重来，while( count > 1 ) 永远退不出去，直到卡满 20 秒超时，这里的逻辑完全是错误的。由于栈帧优化是 -O1 就开始的，所以 -O1 $\sim$ -O3 都会出现这个问题。

------

<br>

### 3.7 -O3 向量化与指令集选项不匹配（特殊）

全部 144 个样本里**唯一一例编译期 error（compile_failed）**出现在 loop_12_squared_distance/O3. 这份代码本身的 C 语法并没有写错，报错原因是模型用了超出当前 `-march=x86-64` 编译选项支持范围的 SSE4.1 内联函数：

<div class="code-compare" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">参考 C 源码</span><span class="pane-file">loop_12.c</span></div>

```c
int target( const int* values,
            int count, int k ){
  int total = 0;
  for( int i = 0; i < count; ++ i ){
    int diff = values[ i ] - k;
    total += diff * diff;
  }
  return total;
}
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">GCC -O3 汇编</span><span class="pane-file">O3.asm</span></div>

```nasm hl_lines="5 6 7 8 9 10 11"
.L4: ; 每次处理 4 个 int( SSE2 )
  movdqu    xmm0, [rax]
  add       rax, 16
  ; xmm3 = [ k, k, k, k ]
  psubd     xmm0, xmm3    ; diff
  movdqa    xmm1, xmm0
  pmuludq   xmm1, xmm0    ; 偶平方
  psrlq     xmm0, 32      ; 奇右移
  pmuludq   xmm0, xmm0    ; 奇平方
  pshufd    xmm1, xmm1, 8
  pshufd    xmm0, xmm0, 8
  punpckldq xmm1, xmm0    ; 拼 4 项
  paddd     xmm2, xmm1
  cmp       rax, rdx
  jne       .L4
```

</div>
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-title">AI 反编译代码</span><span class="pane-file">O3/candidate.c</span></div>

```c hl_lines="1 7 13 14"
#include <immintrin.h>
int target( const int* values,
            int count, int k ){
  if( count <= 0 ){ return 0; }
  int result = 0, i = 0;
  // count = 3 时由末尾的标量循环处理
  if( count <= 2 ){ /* 标量 */ }
  __m128i k_v = _mm_set1_epi32( k );
  __m128i sum = _mm_setzero_si128( );
  int end = ( count / 4 ) * 4;
  for( i = 0; i < end; i += 4 ){
    /* loadu & sub_epi32 ... */
    __m128i sq =
      _mm_mullo_epi32( diff, diff );
    sum = _mm_add_epi32( sum, sq );
  }
  /* 水平归约 + 尾部标量循环 */
}
```

</div>
</div>

这里有一个挺有意思的指令集细节：生成数据集时固定的架构参数是 `-march=x86-64`，这个最基础的 64 位指令集只默认包含 **SSE 和 SSE2**，不包含 SSE4.1. 但在 SSE2 里，并没有一条能直接对 4 个 32 位整数同时做乘法并保留低 32 位的指令（pmulld 要到 SSE4.1 才有），SSE2 只有 pmuludq，每次只能算 XMM 寄存器里第 0、第 2 这两个偶数位置上的 32 位乘法（结果占 64 位）。所以 GCC 在 -O3 下为了向量化 diff * diff，不得不连用了 7 条指令：先用 pmuludq 算偶数位平方，再用 `psrlq xmm0, 32` 把第 1、第 3 奇数位移到偶数位上做第二次 pmuludq，最后用 pshufd 和 punpckldq 把四个乘积的低 32 位重新拼回一个寄存器，循环结束后再用 Project 1 里分析过的 psrldq + paddd 累加树归约成标量返回值。

AI 其实看懂了这串 pmuludq + 移位拼接是在算 4 个 32 位整数的平方，但它没有把整段向量化代码还原回左栏那种简单的标量 for 循环，而是直接 `#include <immintrin.h>` 照着写了一份 SIMD 代码，并且挑了更省事的 **SSE4.1** 内联函数 `_mm_mullo_epi32( diff, diff )`. 回测脚本同样使用 `-march=x86-64 -O0` 编译这份代码时，smmintrin.h 里的目标属性检查不通过，直接报错：

```text
smmintrin.h:326:1: error: inlining failed in call to 'always_inline' '_mm_mullo_epi32': 
  target specific option mismatch
```

所以严格来说，这个指令集的错误不是 AI 的问题，是因为我的实验设置没有做出严格的范围限制（超纲了）。

O3.asm 用 `lea eax, [rsi-1]; cmp eax, 2; jbe .L6` 判断正数 count 是否不超过 3，满足时直接走标量路径。候选代码的提前返回分支只覆盖 count <= 2. 当 count = 3 时，向量循环的上界 ( count / 4 ) * 4 等于 0，循环一次都不会执行，末尾的标量循环从 i = 0 开始处理全部三个元素。结果也是正确的。

------

<br>

### 3.8 错误追溯表（Error Traceability Table）

按照任务要求，下表将前面各类错误对应的典型失败样本、能触发对应错误的测试样例（期望返回值 vs. 实际返回值）、AI 生成的错误 C 代码片段以及对应的汇编指令行号整理如下：

<table class="trace-table">
  <thead>
    <tr>
      <th class="col-sample"><strong>样本</strong></th>
      <th class="col-trigger"><strong>错误类型与触发样例</strong></th>
      <th class="col-c"><strong>AI 生成的错误 C 代码</strong></th>
      <th class="col-asm"><strong>对应的汇编片段与行号</strong></th>
      <th class="col-why"><strong>错误原因</strong></th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">conditional_01/O1</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [-11, -1, 1]<br>
        输出: -2 -> 0
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O1/candidate.c</span></div>

```c
if( x > -11 ){
  return y - z;
}else{
  return y + z;
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O1.asm:14-18</span></div>

```nasm
mov   eax, esi
sub   eax, edx
add   esi, edx
cmp   edi, -11
cmovg eax, esi
```

</div>
      </td>
      <td class="trace-reason">
        <strong>cmovg 覆盖方向写反</strong>：x &gt; -11 时应用 ESI (即 y + z) 覆盖 EAX (即 y - z)，两分支返回值颠倒
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">switch_02/O2</div></td>
      <td class="trace-trigger">
        execution_failed<br>
        输入: [-1, 4, 3]<br>
        输出: 7 -> SIGSEGV
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O2/candidate.c</span></div>

```c
if( x > 7 ){
  return y + z;
}
/* jump_table[ 8 ] */
goto *jump_table[ x ];
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O2.asm:2-5</span></div>

```nasm
cmp edi, 7
ja  .L2
mov edi, edi
jmp QWORD [.L4+rdi*8]
```

</div>
      </td>
      <td class="trace-reason">
        <strong>无符号 ja 误译为有符号比较</strong>：x &gt; 7 未拦截负数，x = -1 时跳转表负下标越界崩溃
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">switch_09/O2</div></td>
      <td class="trace-trigger">
        execution_failed<br>
        输入: [-7, 5, 3]<br>
        输出: 1 -> SIGSEGV
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O2/candidate.c</span></div>

```c
x += 6;
if( x > 7 ){
  return y * 2 - z;
}
goto *jump_table[ x ];
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O2.asm:2-5</span></div>

```nasm
add edi, 6
cmp edi, 7
ja  .L2
jmp QWORD [.L4+rdi*8]
```

</div>
      </td>
      <td class="trace-reason">
        <strong>负区间平移后漏掉无符号检查</strong>：x = -7 加 6 后为 -1，绕过 x &gt; 7 触发段错误
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">switch_01/O2</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [-1, 4, 3]<br>
        输出: -3 -> 0
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O2/candidate.c</span></div>

```c
int result = -4;
if( x <= 7 ){
  result =
    switch_table[ x ];
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O2.asm:2-6</span></div>

```nasm
mov eax, -4
cmp edi, 7
ja  .L2
mov edi, edi
mov eax, ["CSWTCH.1"+rdi*4]
```

</div>
      </td>
      <td class="trace-reason">
        <strong>常量表负下标越界读脏数据</strong>：未拦截负数，读取了栈上 switch_table[ -1 ] 的未知值
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">loop_01/O0</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [[5], 5]<br>
        输出: 0 -> 5
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O0/candidate.c</span></div>

```c
if( k >= values[ i ] ){
  sum += values[ i ];
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O0.asm:16-18</span></div>

```nasm
mov eax, DWORD PTR [rax]
cmp DWORD PTR [rbp-32], eax
jge .L3
```

</div>
      </td>
      <td class="trace-reason">
        <strong>跳过条件未取反</strong>：<code>jge .L3</code> 在 k &gt;= values[ i ] 时跳过累加，AI 直接当成累加条件
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">conditional_07/O1</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [4, 4, 0]<br>
        输出: 8 -> -4
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O1/candidate.c</span></div>

```c
eax &= esi;
if( ( eax & 4 ) == 0 ){
  return edi + esi;
}else{
  return edx - edi;
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O1.asm:2-5</span></div>

```nasm
mov  eax, edi
and  eax, esi
test al, 4
je   .L2
```

</div>
      </td>
      <td class="trace-reason">
        <strong>test + je 分支反置</strong>：结果为 0 应跳 .L2，AI 写成 == 0 却执行紧随其后的非零分支
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">switch_10/O1</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [0, 2, 4]<br>
        输出: 7 -> -2
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O1/candidate.c</span></div>

```c
switch( x ){
  case 0: return y - z;
  case 1: return y + 3;
  /* 其余均直接 return */
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O1.asm:15-24</span></div>

```nasm
; 各分支均 jmp .L9
.L9:
  mov   ecx, 1
  sub   ecx, eax
  test  eax, eax
  cmovs eax, ecx
  add   eax, edx
  ret
```

</div>
      </td>
      <td class="trace-reason">
        <strong>公共尾块整段丢失</strong>：误把跳向公共尾块的 <code>jmp .L9</code> 当成直接返回，漏掉负数翻转与 +z
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">switch_04/O2</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [0, 4, 3]<br>
        输出: 10 -> 7
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O2/candidate.c</span></div>

```c
switch( x ){
  case 0: y += z; break;
  case 1: y += y; break;
  /* ... */
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O2.asm:15-22</span></div>

```nasm
.L8: add edx, esi
.L7: add edx, edx
.L6: mov eax, edx
     sub eax, esi
     ret
```

</div>
      </td>
      <td class="trace-reason">
        <strong>fall through 被强插 break 截断</strong>：顺序滑落的三个标签被拆成独立分支，break 切断了 fall through
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">conditional_08/O2</div></td>
      <td class="trace-trigger">
        behavior_failed<br>
        输入: [1, 2, -1]<br>
        输出: -2 -> 0
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O2/candidate.c</span></div>

```c
if( x >= y ){
  if( y > x ){ return y; }
  ...
}else{
  if( x <= y ){
    return x + z;
  }
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O2.asm:2-8, 13-14</span></div>

```nasm
cmp    edi, esi
jge    .L2
...
cmp    edi, esi
cmovnb eax, edx
; .L2: cmp / jb .L1
```

</div>
      </td>
      <td class="trace-reason">
        <strong>有符号与无符号比较混淆</strong>：把无符号 cmovnb、jb 当有符号比较，写出永假和永真分支
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">loop_07/O1</div></td>
      <td class="trace-trigger">
        execution_failed<br>
        运行满 20s 超时终止<br>
        (SIGKILL, 143)
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O1/candidate.c</span></div>

```c
while( count > 1 ){
  ...
  ++i; ++j;
  if( j >= count ){
    i = 0; j = 0;
  }
}
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O1.asm:13-19</span></div>

```nasm
.L6:
  add r9d, 1
  sub r8d, 1
  add rdi, 4
.L8:
  cmp r8d, 1
  je  .L2
```

</div>
      </td>
      <td class="trace-reason">
        <strong>忽略计数寄存器递减导致死循环</strong>：把剩余计数 R8D 当成固定 count，漏掉 <code>sub r8d, 1</code>
      </td>
    </tr>
    <tr>
      <td class="trace-sample-col"><div class="trace-sample">loop_12/O3</div></td>
      <td class="trace-trigger">
        compile_failed<br>
        编译报错<br>
        (smmintrin.h:326)
      </td>
      <td class="trace-code-c" markdown="1">
<div class="code-pane trace-err" markdown="1">
<div class="pane-head"><span class="pane-file">O3/candidate.c</span></div>

```c
#include <immintrin.h>
...
__m128i squared =
  _mm_mullo_epi32(
    diff, diff );
```

</div>
      </td>
      <td class="trace-code-asm" markdown="1">
<div class="code-pane" markdown="1">
<div class="pane-head"><span class="pane-file">O3.asm:21-27</span></div>

```nasm
movdqa    xmm1, xmm0
pmuludq   xmm1, xmm0
psrlq     xmm0, 32
pmuludq   xmm0, xmm0
pshufd    xmm1, xmm1, 8
pshufd    xmm0, xmm0, 8
punpckldq xmm1, xmm0
```

</div>
      </td>
      <td class="trace-reason">
        <strong>指令集选项不匹配</strong>：将 <code>-march=x86-64</code> 下的 SSE2 乘法还原成 SSE4.1 函数，导致内联失败。<br>count = 3 时由尾部标量循环处理。启用 SSE4.1 后复测通过 46/46. 
      </td>
    </tr>
  </tbody>
</table>

------

<br><br>

## 四、总结

### 4.1 Summary

把 Project 1 的正向编译实验和这次 Project 2 的反编译测试放在一起看，感触比较深的一点是：**编译本身是一个丢信息的过程**。高级语言里写得很清楚的变量名、有符号/无符号类型、if-else 或 switch 的结构边界，编译到汇编之后全都被压成了寄存器读写和标志位跳转。对 `qwen3-coder-flash-2025-07-28` 来说，写出能通过 GCC 编译的 C 代码并不难（144 个样本编译通过了 143 个，达到 99.3%），真正难的是把那些被编译器化简和合并过的逻辑重新对齐回来，最终全部测试样例都跑对的只有 37 个（25.7%）.

在代码结构和优化等级两个维度上，测试结果也呈现出很明确的规律：

- 按结构看，loop 的还原准确率最高（43.8%），即使开到 -O2、-O3 也能保持 50% 通过率，因为循环的指针步进和回跳结构比较固定；switch（20.8%）一开优化就容易在跳转表的负数边界上触发段错误，或者把公共尾块和 fall through 弄丢；conditional 通过率最低（12.5%），多层条件一旦被 **cmov** 改写成无分支指令，模型非常容易写反分支结果。
- 按优化等级看，并不是优化级别越高越难反编译，反而是 **-O1 成了明显的低谷（11.1%）**，比 -O2（25.0%）和 -O3（22.2%）低了不少。-O1 刚好去掉了 -O0 直观的栈帧变量，开始大量复用寄存器和使用 **cmov**，但控制流又没有像 -O2 那样整理规整，模型在这类汇编上最容易跟丢状态。

从具体的错误案例也能看出，直接让大模型对着纯汇编一步生成 C 代码，很多失误其实都卡在固定的几类指令模式上（比如 **ja / jb / cmovnb** 的无符号含义、**cmov** 的覆盖方向、跳过分支的条件取反）。如果要在此基础上提高反编译准确率，一方面可以先借助 IDA 或 Ghidra 这类传统反编译器把控制流图和基础类型恢复出来，再让 LLM 做代码化简（比如把 -O3 那种几十行的 SSE2 向量归约循环折叠回几行普通 for 循环，而不是直接输出带 `<immintrin.h>` 的向量化代码，因为后者可读性很差）；另一方面，只要在生成后加一轮简单的“编译 + 负数/零值边界样例测试”反馈，像跳转表漏判 x < 0 引发的 SIGSEGV 和明显的死分支问题其实很容易被模型自动拦截并修掉。

<br>

### 4.2 加入反编译 SKILL 的对照实验

为了验证上述指令模式错误能否直接通过提示词约束加以改善，将第 3 节归纳出的“高频易错点”提炼成一份精简的 SKILL.md（共 6 条规则），追加在原 prompt 之后重新测试全部 144 个样本。模型（`qwen3-coder-flash-2025-07-28`）、解码参数（temperature = 0、max_tokens = 2048）、输入汇编和 Compiler Explorer 回测配置均保持不变，提示词中不提供任何参考源码、测试输入或期望返回值，只是对部分规则的阐述：

!!! note "SKILL.md — x86-64 汇编转 C17 核心准则"
    1. **固定头文件与目标指令集**：开头总是写上 `#include <stdint.h>` 与 `#include <emmintrin.h>`. 目标架构为 `-march=x86-64`（仅支持到 SSE2，严禁调用 _mm_mullo_epi32 等 SSE4.1 函数；pmuludq 用 _mm_mul_epu32，psrldq 按字节右移用 _mm_srli_si128；注意 `lea eax, [rsi-1]; cmp eax, 2; jbe` 代表长度 1 $\sim$ 3）.
    2. **参数映射与变量完整声明**：System V 参数严格依次为 1: rdi/edi、2: rsi/esi、3: rdx/edx、4: rcx/ecx、5: r8、6: r9，返回 eax（切勿对调第 2、3 个参数）。函数内用到的所有寄存器变量必须在函数顶部全部显式声明并初始化；对 int* 指针，汇编字节偏移 +4 对应 C 指针 +1.
    3. **条件跳转避免漏取反（推荐使用 goto 直译）**：Intel 语法 `cmp A, B; jge .L3` 表示 A >= B 时跳到 `.L3`（即跳过紧随其后的代码） —— 要么直译为 `if( A >= B ) goto L3;`，要么取反为 `if( A < B ){ ... }`，切勿写成 `if( A >= B ){ 紧随其后的代码 }`. 保留 switch 连续贯穿与多分支汇合的公共尾块；C 标签去掉前导点（写 `L3:`，禁写 `.L3`）.
    4. **cmov 覆盖方向与标志位保持**：`cmovcc dst, src` 表示条件成立时用右操作数 src 覆盖左操作数 dst，译为 `if( cond ) dst = src;`（条件不成立保留 dst 旧值）。mov 和 lea 不修改标志位；若 cmp/test 与 cmov/jcc 之间夹有 mov/lea，先在 cmp/test 处保存比较结果再更新寄存器。
    5. **无符号与有符号比较**：凡带 a/b 的助记符（**ja/jae/jb/jbe/jnb/cmovnb**，含查表和移位前的上界检查）必须将两侧强转为 ( uint32_t ) 比较（如 `cmp edi, 7; ja .L2` 写 `if( ( uint32_t ) x > 7U )` 以同时拦截负数）；带 g/l 的助记符按有符号 ( int32_t ) 比较。`test A, B` 对两操作数做按位与 ( A & B ).
    6. **右移与除法指令**：shr 是无符号逻辑右移，sar 才是有符号算术右移；cdq + idiv d 同时更新商 eax = a / d 和余数 edx = a % d.

加入 SKILL 前后在 144 个样本上的配对测试结果对比如下：

<figure markdown id="fig-skill-result">
  ![加入 SKILL 前后 144 样例反编译结果对比](graphs_p2/skill_result.svg){ width="900" }
  <figcaption>加入 SKILL 前后 144 样例反编译结果对比</figcaption>
</figure>

| **统计角度** | **原提示词 (Baseline)** | **加入 SKILL (With SKILL)** | **变化** |
| :--- | :---: | :---: | :---: |
| **全部行为通过 (Passed)** | **37 / 144 (25.7%)** | **53 / 144 (36.8%)** | **+16 (+11.1%)** |
| **编译通过 (Compile)** | 143 / 144 (99.3%) | 131 / 144 (91.0%) | -12 (-8.3%) |
| **失败类型细分 (Wrong / Run / Compile)** | 100 / 6 / 1 | 70 / 8 / 13 | -30 / +2 / +12 |
| **按结构：Loop** | 21 / 48 (43.8%) | 16 / 48 (33.3%) | -5 (-10.4%) |
| **按结构：Conditional** | 6 / 48 (12.5%) | **10 / 48 (20.8%)** | **+4 (+8.3%)** |
| **按结构：Switch** | 10 / 48 (20.8%) | **27 / 48 (56.3%)** | **+17 (+35.4%)** |
| **按优化等级：-O0** | 16 / 36 (44.4%) | **18 / 36 (50.0%)** | **+2 (+5.6%)** |
| **按优化等级：-O1** | 4 / 36 (11.1%) | **11 / 36 (30.6%)** | **+7 (+19.4%)** |
| **按优化等级：-O2** | 9 / 36 (25.0%) | **14 / 36 (38.9%)** | **+5 (+13.9%)** |
| **按优化等级：-O3** | 8 / 36 (22.2%) | **10 / 36 (27.8%)** | **+2 (+5.6%)** |

整体来看，加入这 6 条规则后，全部样例通过数从 37 例提升至 53 例（通过率提高 11.1 个百分点），逻辑返回值错误（Wrong return）从 100 例下降到 70 例。但是发现，共有 **31 个**原先失败的样本变为全部通过，同时有 **15 个**原先通过的样本出现错误：

- **Switch 提升最明显（10/48 -> 27/48）**：按要求对 ja 加上 ( uint32_t ) 强转并区分无符号 shr 后，原先负数越界崩溃的 switch_02/O2, O3、switch_09/O3 以及常量表越界的 switch_01/O2, O3 全部通过；用 goto 保留汇合块后，此前 0 样例通过的 switch_10/O1 与 switch_11/O1 $\sim$ O3 也恢复正确。
- **-O1 低谷与条件分支改善（4/36 -> 11/36）**：四档优化通过率均高于基线，其中 -O1 从 11.1% 升至 30.6%.
- **长循环上出现副作用（Loop 从 21/48 降至 16/48）**：新增的 15 个失败样本中有 11 个在 loop 组，编译错误也增至 13 例。主要原因是改用 goto 和寄存器变量直接反编译较长的数组循环时，单次生成容易在后半段漏声明临时寄存器名（如 ecx、eax 未声明），或把 64 位数组指针存入 32 位 int 造成地址截断崩溃；这类声明与类型问题仍需配合一轮编译器报错反馈来调整，目前我没有添加这个反馈。

我认为在检验 AI 反编译能力的时候应着重测试其一次性成功的概率，而非对同一测试函数多次采样统计成功率，毕竟实际应用场景并非从若干生成结果中筛选一个出来，而是直接使用其生成的结果。此外，本次测试的模型（`qwen3-coder-flash-2025-07-28`）隐式思维链推理的能力或许不够，而且这次只是使用 LLM 生成结果，不是用 Agent “生成+验证”多次迭代，因此，总体的反编译结果不甚理想。

<br><br>

## 参考资料

- 评测基准与相关论文：
    - Hailong Jiang et al., *Proceedings of the 42nd International Conference on Machine Learning (ICML)*, PMLR 267:27851–27872, 2025. 
    - Q. Zhang and Z. Li, *"CoDe-R: Refining Decompiler Output with LLMs via Rationale Guidance and Adaptive Inference,"* *2026 International Joint Conference on Neural Networks (IJCNN)*, Maastricht, Netherlands, 2026. 
    - Zeyu Gao et al., *"DecompileBench: A Comprehensive Benchmark for Evaluating Decompilers in Real-World Scenarios,"* *Findings of the Association for Computational Linguistics: ACL 2025*. 
- 调用约定与指令集文档：[System V Application Binary Interface — AMD64 Architecture Processor Supplement](https://gitlab.com/x86-psABIs/x86-64-ABI)
- 编译器与平台文档：[GCC 16.2 Optimize Options](https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html)、[Compiler Explorer REST API Documentation](https://github.com/compiler-explorer/compiler-explorer/blob/main/docs/API.md)
