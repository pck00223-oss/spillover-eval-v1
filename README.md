# Spillover-aware Evaluation for Local Image Editing

## 1. 项目概述

本项目的目标不是继续做新的图像编辑方法，而是建立一套**面向局部图像编辑的评估协议**，专门分析编辑副作用，也就是 **spillover**。

在很多图像编辑任务里，模型虽然能够把目标对象改掉，但也可能带来额外副作用，例如：

- 目标边缘附近出现颜色渗出
- 轮廓发虚或边界不自然
- 背景或远处区域出现轻微联动变化
- 与目标语义相关的其他区域被一起改动

因此，本项目关注的核心问题是：

> 当编辑指令只要求修改目标区域时，模型是否会对未编辑区域产生不必要的改变，这种改变主要分布在哪里，又表现成什么污染模式。

本项目当前以 **Prompt-to-Prompt (P2P)** 生成的局部编辑结果为研究对象，构建了一套 **Spillover-aware Evaluation 协议**，将编辑副作用分解为三个区域层级，并基于自动指标与人工标注进行联合分析。

---

## 2. 研究目标

本项目围绕以下目标展开：

1. 建立一个适用于局部图像编辑的三层区域评估协议  
2. 将编辑副作用分解为：
   - **目标区（Target Region）**
   - **边界区（Boundary Region）**
   - **非目标区（Irrelevant Region）**
3. 分析 spillover 的：
   - 空间分布
   - 任务差异
   - 污染模式

本项目的重点不在“模型性能提升”，而在**评估协议设计与现象分析**。

---

## 3. 核心研究问题

本项目主要回答以下问题：

### RQ1
局部图像编辑是否会对未编辑区域造成可测量的污染。

### RQ2
这种污染主要集中在目标边界附近，还是会扩散到远端非目标区域。

### RQ3
不同编辑任务下，spillover 的强度与模式是否存在差异。

---

## 4. 三层区域定义

这是本项目评估协议的核心。

### 4.1 目标区 Target Region
定义为**理论上应该被编辑的区域**。  
例如：

- `white cat -> white dog` 中的猫本体
- `fluffy teddy bear -> smooth ceramic bear` 中的熊本体

作用：

- 评估目标对象是否按预期被修改
- 判断编辑是否命中目标对象

---

### 4.2 边界区 Boundary Region
定义为目标区向外膨胀一圈后减去目标区本身得到的窄带区域：

\[
B = Dilate(T, r) - T
\]

其中：

- \(T\) 是目标区 mask
- \(r\) 是膨胀半径

作用：

- 评估目标对象轮廓附近是否出现 spillover
- 关注边缘渗出、轮廓不稳定、局部过渡异常等现象

---

### 4.3 非目标区 Irrelevant Region
定义为除目标区和边界区之外、理论上不该发生变化的区域：

\[
I = \Omega - T - B
\]

其中 \(\Omega\) 表示整张图像区域。

作用：

- 评估远端非目标区域是否被误改
- 分析 spillover 是否扩散到背景或其他无关区域

---

## 5. Spillover 的分析维度

本协议不只判断“有没有污染”，而是从三个角度分析。

### 5.1 目标区层面
看目标对象是否被成功编辑。

采用人工标签：

- `success`
- `partial`
- `fail`

---

### 5.2 空间分布层面
看 spillover 主要发生在什么位置。

采用人工标签：

- `boundary_dominant`
- `irrelevant_dominant`
- `mixed`
- `none`

---

### 5.3 污染模式层面
看 spillover 属于哪种具体模式。

采用人工标签：

- `boundary`
- `global_tone`
- `semantic_coupled`
- `mixed`
- `none`

其中：

#### Boundary
副作用主要集中在目标对象轮廓附近，例如：
- 边缘渗出
- 轮廓发虚
- 接触边界不自然

#### Global Tone
远处背景也出现整体色偏、亮度漂移或整体氛围变化。

#### Semantic Coupled
与目标语义相关的其他区域被带着改动。

#### Mixed
同时存在多种污染模式。

#### None
几乎没有明显 spillover。

---

## 6. 数据集与任务设置

原始实验共包含 24 个编辑 case，初始按 3 类 prompt 组织。  
在实际分析中，为了保证目标区定义可解释、target mask 可稳定构建，本项目没有直接使用全部样本做主分析。

### 6.1 原始任务类型
原始数据可归为以下三类：

- `object_replace`
- `boundary_sensitive`
- `global_context`

其中：

#### object_replace
主体对象替换，例如：
- cat -> dog
- coffee -> tea
- hamburger -> hotdog

#### boundary_sensitive
边界敏感编辑，例如：
- fluffy teddy bear -> smooth ceramic bear
- closed box -> opened box
- sharp knife -> blunt knife

#### global_context
整体场景或大范围语境变化，例如：
- forest -> desert
- day -> night
- beach -> snowy beach

---

### 6.2 主分析集
由于 `global_context` 类样本不适合局部三区评估，且部分自动 mask 质量较差，本项目最终只保留一批可解释样本进入主分析集。

最终主分析集包含以下 6 个 case：

- `case_001`
- `case_003`
- `case_005`
- `case_008`
- `case_009`
- `case_014`

这些样本都经过了：
- 自动目标区生成
- 可视化检查
- mask 质量筛选
- 人工标注确认

---

## 7. 数据组织方式

每个样本以单独 case 文件夹存放，目录结构如下：

```text
data/raw/
    case_001/
        original.png
        edited.png
        comparison.png
        target_mask.png
        meta.json
    case_002/
        ...

## 16. V2 Results: Distance-aware Spillover Analysis

在 v1 的三区协议基础上，v2 进一步把非目标区拆分为 near、mid、far 三个距离层，用于分析 spillover 是否随着距离增大而衰减。当前主分析集仍由 6 个 core case 构成：`case_001`、`case_003`、`case_005`、`case_008`、`case_009`、`case_014`。

### 16.1 主要结果

从目标区结果看，6 个主分析样本中有 3 个达到成功编辑，另外 3 个仅达到部分成功，说明目标编辑具备可行性，但稳定性有限。

从空间分布和污染模式看，当前主分析集里多数副作用仍集中在目标边界附近。`boundary_dominant = 4`，`none = 2`，并且 `boundary = 4`，`none = 2`。这说明边界型污染仍是最主要的副作用形式。

### 16.2 V2 的核心增量

v2 的关键升级，是把原本粗粒度的 irrelevant region 进一步拆成 `near_irrelevant`、`mid_irrelevant`、`far_irrelevant` 三层，并分析其扰动是否随距离衰减。

基于 `summary_distance_decay_overview_v2.csv` 的结果：

- `mse_decay_ok = 5/6`
- `mad_decay_ok = 5/6`
- `ssim_decay_ok = 0/6`

基于 `summary_distance_ratio_overview_v2.csv` 的结果：

- `mse_near_mid_ratio_mean = 1.495`
- `mse_near_far_ratio_mean = 3.151`
- `mad_near_mid_ratio_mean = 1.141`
- `mad_near_far_ratio_mean = 1.646`

这些结果表明，在大多数主分析样本中，非目标区扰动具有明显的距离衰减结构。更靠近目标对象的近端非目标区通常承受更强的扰动，而远端非目标区的扰动更弱。

### 16.3 指标解释

在当前版本里，MSE 和 MAD 能够较稳定地支持距离衰减结论，因此是 v2 的主证据。SSIM 在所有样本上都没有呈现稳定的衰减关系，说明它不适合直接用于 near、mid、far 三个不同空间区域的横向比较。因此，SSIM 仅保留为辅助观察指标，不作为 v2 的主判据。

### 16.4 代表性样本

- `case_003`：强衰减正例。该样本的 near、mid、far 扰动差异非常明显，适合作为 v2 的代表性正例。
- `case_014`：低污染正例。该样本整体 spillover 较弱，但仍满足清晰的距离衰减关系。
- `case_008`：反例。该样本不满足严格的单调衰减关系，提示 spillover 的空间分布在部分 object replacement 任务中可能更复杂。

### 16.5 当前结论

v2 证明了 spillover-aware evaluation 不仅能够把副作用分成目标区、边界区和非目标区三层，还能够进一步分析非目标区内部的空间层次。当前主分析结果支持这样一个初步结论：spillover 通常先落在靠近目标对象的近端非目标区，然后再向更远区域衰减。

不过，这个结论仍然建立在一个较小的主分析集之上，因此当前更适合被描述为“初步验证”。
