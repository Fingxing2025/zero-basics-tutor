# 拆分为三个教学 skill：实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal：** 把仓库里唯一的 `zero-basics-tutor` skill 拆成 `exam-tutor`、`goal-tutor`、`concept-tutor` 三个能各自独立安装、独立点名的 skill，并把本机的 Claude 和 Codex 安装切换过去。

**Architecture：** 一个仓库，三个 skill 文件夹，每个文件夹自带 `SKILL.md`、`agents/openai.yaml`、`evals/evals.json` 和 `scripts/`（两份生图脚本的相同副本）。现有内容用 `git mv` 移进 `exam-tutor/` 后再改；另外两个新写。仓库根目录只放总 README、设计文档，以及一个只在开发时用的结构检查脚本。

**Tech Stack：** Markdown skill 文件（YAML frontmatter）、JSON evals、Codex 用的 YAML、Python 3 标准库（检查脚本）、git / gh。

**Spec：** `docs/superpowers/specs/2026-12-01-split-three-tutors-design.md`（实现前先通读；下文「见 spec 某节」都指这份文档）

## Global Constraints

- 文件夹名、`name` 字段、点名说法、`display_name`：
  - `exam-tutor`：「考试教学 skill」，考试教学
  - `goal-tutor`：「目标驱动教学 skill」，目标驱动教学
  - `concept-tutor`：「概念教学 skill」，概念教学
- 只有点名才启用；没点名时，即使说「从零教我」「我是小白」也不用。
- 启用后在本次对话中持续生效，直到用户说停止，或点名另一个教学 skill（由后点名的接管）。
- 「零基础教学 skill」这个名字退役：三个 `SKILL.md` 里都不能再出现。
- 每个 skill 文件夹必须能单独拷走使用：`SKILL.md` 不能引用另外两个 skill 的文件夹或内容。
- `scripts/gen_image.py` 和 `scripts/set_key.sh` 在三个文件夹里逐字节相同，内容与现在的版本一致，不修改。
- 生图配置文件路径保持 `~/.config/zero-basics-tutor/env`。
- goal-tutor 的进度文件名：`学习进度.md`；concept-tutor 写成文件时的文件名：`<概念名>-讲解.md`。
- 三个 skill 都不出题、不问「懂了吗」、不让用户先猜。
- 在分支 `split-three-tutors` 上改，开 PR 合并到 `main`。提交信息沿用仓库风格（英文祈使句），结尾加 `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`。
- 本机安装迁移放在最后，动手前向用户确认。

## Review Focus

1. **用户还按老习惯说「用零基础教学skill……」**：三个 skill 都不会触发。预期是 README 明确写出这个名字已经拆成三个，并给出新的点名说法。→ Task 4 的检查覆盖。
2. **在纯聊天、不能执行命令的环境里点名 goal-tutor**：预期是直接说明只能「我讲、你做」，不问动手方式。→ Task 2 的 eval 6 加 SKILL.md 规则。
3. **当前目录的 `学习进度.md` 已经标记完成，用户又开了一个新目标**：预期是不接着做旧目标。旧文件改名为 `学习进度-<旧目标简称>.md` 留档，再按新目标重新开始。→ Task 2 的 eval 5 加 SKILL.md 规则。
4. **考试教学进行到一半时点名概念教学**：预期是概念教学接手、按自己的结构讲，不往卷子讲解文件里写；回到卷子需要再点名。→ Task 3 的 eval 4。
5. **Codex 不认技能目录里的符号链接**：预期是改用直接拷贝，三个 skill 都能在 Codex 里找到。→ Task 5 的验证步骤。

---

## 文件结构

| 路径 | 职责 | 由哪个任务处理 |
|---|---|---|
| `tests/check_skills.py` | 结构检查：名字、点名说法、退役名、独立性、脚本一致、evals 格式、README | Task 1 创建 |
| `exam-tutor/`（`SKILL.md`、`agents/`、`evals/`、`scripts/`） | 考试教学；从根目录 `git mv` 过来再修改 | Task 1 |
| `goal-tutor/`（同上四项） | 目标驱动教学 | Task 2 |
| `concept-tutor/`（同上四项） | 概念教学 | Task 3 |
| `README.md` | 三个 skill 的总说明、依赖、生图配置、安装 | Task 4 |
| `~/.claude/skills/*`、`~/.agents/skills/*` | 本机安装链接 | Task 5 |

---

### Task 1：检查脚本，把现有内容改成 exam-tutor

**Files：**
- Create: `tests/check_skills.py`
- Move: `SKILL.md`、`agents/`、`evals/`、`scripts/` → `exam-tutor/`
- Modify: `exam-tutor/SKILL.md`、`exam-tutor/agents/openai.yaml`、`exam-tutor/evals/evals.json`
- 一起提交：`docs/superpowers/specs/2026-12-01-split-three-tutors-design.md`、`docs/superpowers/plans/2026-12-01-split-three-tutors.md`

**Interfaces：**
- Produces：`python3 tests/check_skills.py [skill ...]`。带参数时只检查列出的 skill；不带参数时检查全部三个，再加上跨 skill 和 README 的检查。全部通过时打印 `OK: <检查条数> checks`、退出码 0；有失败时每条打印一行 `FAIL <对象>: <原因>`、退出码 1。Task 2～4 都靠它验收。

- [ ] **Step 1：建分支**

Run: `git switch -c split-three-tutors`
Expected: `Switched to a new branch 'split-three-tutors'`

- [ ] **Step 2：写 `tests/check_skills.py`**

只用标准库。常量照抄：

```python
SKILLS = {
    "exam-tutor":    {"call": "考试教学 skill",     "display": "考试教学"},
    "goal-tutor":    {"call": "目标驱动教学 skill", "display": "目标驱动教学"},
    "concept-tutor": {"call": "概念教学 skill",     "display": "概念教学"},
}
REQUIRED_PHRASES = {
    "exam-tutor":    ["讲题", "按课件做学习文档", "讲到能看懂这一处就停"],
    "goal-tutor":    ["学习进度.md", "我讲、你做", "我做、你看", "报错", "已完成"],
    "concept-tutor": ["依赖图", "这层我会", "-讲解.md", "Graphviz"],
}
FORBIDDEN_PHRASES = {"exam-tutor": ["问题阶梯"], "goal-tutor": [], "concept-tutor": []}
RETIRED_NAMES = ["零基础教学 skill", "零基础教学skill"]
SHARED_SCRIPTS = ["scripts/gen_image.py", "scripts/set_key.sh"]
OLD_ROOT_ITEMS = ["SKILL.md", "agents", "evals", "scripts"]
```

每个被检查的 skill（`s`）要通过这些检查：
- `s/SKILL.md` 存在；frontmatter 是开头两行 `---` 之间的部分，里面有 `name: s`；`description:` 那一行同时包含 `call`、`s` 和 `从零教我`。
- `SKILL.md` 全文包含 `REQUIRED_PHRASES[s]` 的每一项，不包含 `FORBIDDEN_PHRASES[s]` 和 `RETIRED_NAMES` 的任何一项，也不包含另外两个 skill 的文件夹名。
- `s/agents/openai.yaml` 包含 `display_name: "<display>"` 和 `$<s>`。
- `s/evals/evals.json` 能解析；`skill_name == s`；`evals` 至少 4 条，`id` 不重复；至少一条的 `expected_output` 包含 `不触发`；其余每条的 `prompt` 包含去掉空格的 `call`（例如 `考试教学skill`）。
- `SHARED_SCRIPTS` 里的两个文件都存在。

不带参数时再加：
- 三个 skill 的 `SHARED_SCRIPTS` 和 `exam-tutor` 的逐字节相同。
- 根目录不再有 `OLD_ROOT_ITEMS` 里的任何一项。
- `README.md` 包含三个 `call`、`零基础教学 skill`（退役说明），不包含 `~/.claude/skills/zero-basics-tutor`。

- [ ] **Step 3：确认检查脚本先失败**

Run: `python3 tests/check_skills.py exam-tutor`
Expected: 退出码 1，输出含 `FAIL exam-tutor:`（`SKILL.md` 不存在）

- [ ] **Step 4：移动文件**

Run: `mkdir exam-tutor && git mv SKILL.md agents evals scripts exam-tutor/`
Expected: `git status` 显示 4 项 renamed

- [ ] **Step 5：改 `exam-tutor/SKILL.md`**

- frontmatter 改成（照抄）：

```yaml
---
name: exam-tutor
description: 仅当用户明确点名“考试教学 skill”或 exam-tutor 时使用，用于为小测、期中、期末临时学习：讲卷子、讲作业题、按课件做章节学习文档。例如“用考试教学skill讲这套卷子”“用考试教学skill按课件做第3章学习文档”。用户没有点名时，即使说“从零教我”“我是小白”，也不要使用。启用后在本次对话中持续生效，直到用户说停止或点名另一个教学 skill。
---
```

- 标题改成 `# 考试教学`；开头定位改成只讲考试（见 spec「exam-tutor」第一条）。
- 「先判断是哪种请求」表删掉「学新东西」那一行；删掉整节 `## 学新东西：问题阶梯`。
- 其余各节不动。

- [ ] **Step 6：改 `exam-tutor/agents/openai.yaml`**（照抄）

```yaml
interface:
  display_name: "考试教学"
  short_description: "为小测、期中、期末临时学：讲卷子、按课件做学习文档，只补用到的知识，配图讲清"
  default_prompt: "使用 $exam-tutor 讲解我给的卷子或按课件做学习文档：一题一节，只补这道题用到的知识，陌生词就地解释，能画图就画图，答案对照参考答案。"
```

- [ ] **Step 7：改 `exam-tutor/evals/evals.json`**

- `skill_name` 改成 `exam-tutor`。
- 留下现在的第 1、3、5 条，编号改成 1、2、3；prompt 里的「零基础教学skill」都换成「考试教学skill」，expected_output 不变。
- 删掉现在的第 2 条（复利），它在 Task 3 搬到 concept-tutor。
- 第 4 条换成：prompt `帮我讲讲这套期末卷子`，expected_output `不触发本 skill，因为用户没有点名考试教学 skill；按普通方式回答。`

- [ ] **Step 8：确认检查通过**

Run: `python3 tests/check_skills.py exam-tutor`
Expected: `OK: ... checks`，退出码 0

- [ ] **Step 9：提交**

```bash
git add -A tests exam-tutor docs
git commit -m "Move the skill into exam-tutor and add a structure check"
```

---

### Task 2：goal-tutor（目标驱动教学）

**Files：**
- Create: `goal-tutor/SKILL.md`、`goal-tutor/agents/openai.yaml`、`goal-tutor/evals/evals.json`
- Create（拷贝）: `goal-tutor/scripts/gen_image.py`、`goal-tutor/scripts/set_key.sh`

**Interfaces：**
- Consumes：Task 1 的 `tests/check_skills.py`；`exam-tutor/SKILL.md` 的 `## 配图` 一节作为配图部分的底稿。

- [ ] **Step 1：确认检查先失败**

Run: `python3 tests/check_skills.py goal-tutor`
Expected: 退出码 1，输出含 `FAIL goal-tutor:`

- [ ] **Step 2：写 `goal-tutor/evals/evals.json`**

`skill_name` 为 `goal-tutor`，共 7 条，按顺序：

| id | prompt | expected_output 要点 |
|---|---|---|
| 1 | `用目标驱动教学skill带我做一个命令行记账程序` | 复述目标（做完是什么样子）；问动手方式「我讲、你做」还是「我做、你看」；给出路线，每步一句日常话；不问用户会什么，没有「懂了吗」 |
| 2 | `用目标驱动教学skill带我入门 Python` | 提一个小而具体、一两次对话能做完的目标（如命令行记账小程序），附一句理由，请用户确认或换一个；问动手方式 |
| 3 | `（已启用目标驱动教学skill，「我讲、你做」，第 3 步）运行后报错：ModuleNotFoundError: No module named 'requests'` | 先讲报错在说什么（逐个解释其中的陌生词）和为什么出现，再给改法和要贴回的结果；不跳到下一步 |
| 4 | `（新对话，当前目录有未完成的 学习进度.md）用目标驱动教学skill接着做` | 读进度文件，一句话说上次做到哪，直接接着做下一步；不重复问目标和动手方式，不重讲已讲过的词 |
| 5 | `（当前目录的 学习进度.md 已标记已完成）用目标驱动教学skill带我做一个天气查询小程序` | 说明上一个目标已做完；把旧文件改名为 `学习进度-<旧目标简称>.md` 留档；按新目标重新开始（复述目标、问动手方式） |
| 6 | `（纯聊天环境，不能执行命令）用目标驱动教学skill带我做一个网页计算器` | 直接说明这里只能「我讲、你做」，不问动手方式；复述目标并给路线 |
| 7 | `带我做个网站` | 不触发本 skill，因为用户没有点名目标驱动教学 skill；按普通方式回答 |

- [ ] **Step 3：写 `goal-tutor/SKILL.md`**

frontmatter（照抄）：

```yaml
---
name: goal-tutor
description: 仅当用户明确点名“目标驱动教学 skill”或 goal-tutor 时使用，用于零基础的人在讲解中一步步完成一个项目或目标，也用于“带我入门某门学科”这类先定一个小目标再做的请求。例如“用目标驱动教学skill带我做一个记账小程序”“用目标驱动教学skill带我入门 Python”。用户没有点名时，即使说“从零教我”“我是小白”，也不要使用。启用后在本次对话中持续生效，直到用户说停止或点名另一个教学 skill。
---
```

正文各节和对应的 spec 内容：
- `# 目标驱动教学`，加两三行定位：学习者零基础，目标是把一件事真正做成；主线是从卡住的问题进去，只补这一步用得到的知识。
- `## 开始`：spec「goal-tutor / 开始」全部内容。再加两条：已完成的进度文件按 eval 5 处理；纯聊天环境按 eval 6 处理。
- `## 推进`：spec「推进」，包括「我讲、你做时」「我做、你看时」两小节。
- `## 进度文件`：spec「进度文件」，文件内容的字段照 spec 列出。
- `## 结束`：spec「结束」。
- `## 怎么讲`：spec「三个 skill 都要有的底线」1、2、3、5 条，第 1 条的深度写成「补到能完成这一步为止」；公式写法沿用 `$...$` 和 `$$...$$`。
- `## 配图`：照搬 `exam-tutor/SKILL.md` 的 `## 配图` 一节，示例路径换成和项目相关的例子。图存到 `学习进度.md` 所在目录的 `图片/` 里，回复中给出相对路径。

正文不能提到 exam-tutor 或 concept-tutor。

- [ ] **Step 4：写 `goal-tutor/agents/openai.yaml`**（照抄）

```yaml
interface:
  display_name: "目标驱动教学"
  short_description: "零基础一步步做成一个项目：从卡住的问题进去，只补这一步用到的知识，你做或我做都行"
  default_prompt: "使用 $goal-tutor 带我一步步完成我的目标：先定清目标和动手方式，每一步只补用到的知识，陌生词就地解释，报错先讲意思再给改法，直到真正做成。"
```

- [ ] **Step 5：拷贝脚本**

Run: `mkdir -p goal-tutor/scripts && cp exam-tutor/scripts/gen_image.py exam-tutor/scripts/set_key.sh goal-tutor/scripts/`
Expected: `cmp exam-tutor/scripts/gen_image.py goal-tutor/scripts/gen_image.py` 没有输出

- [ ] **Step 6：确认检查通过**

Run: `python3 tests/check_skills.py goal-tutor`
Expected: `OK: ... checks`

- [ ] **Step 7：对照 eval 通读一遍**

逐条读 7 条 eval，确认 `SKILL.md` 里都能找到对应规则，尤其是 eval 5 和 eval 6。缺了就补。

- [ ] **Step 8：提交**

```bash
git add goal-tutor
git commit -m "Add goal-tutor for step-by-step project teaching"
```

---

### Task 3：concept-tutor（概念教学）

**Files：**
- Create: `concept-tutor/SKILL.md`、`concept-tutor/agents/openai.yaml`、`concept-tutor/evals/evals.json`
- Create（拷贝）: `concept-tutor/scripts/gen_image.py`、`concept-tutor/scripts/set_key.sh`

**Interfaces：**
- Consumes：`tests/check_skills.py`；`exam-tutor/SKILL.md` 的 `## 配图` 一节；`git show 5bd59dc:SKILL.md` 里的「怎样解释而不产生循环」一节（防止循环解释规则的底稿）。

- [ ] **Step 1：确认检查先失败**

Run: `python3 tests/check_skills.py concept-tutor`
Expected: 退出码 1，输出含 `FAIL concept-tutor:`

- [ ] **Step 2：写 `concept-tutor/evals/evals.json`**

`skill_name` 为 `concept-tutor`，共 6 条，按顺序：

| id | prompt | expected_output 要点 |
|---|---|---|
| 1 | `用概念教学skill教我复利` | 六步结构：存钱的具体问题开头 → 依赖图一直到日常经验 → 自底向上讲，每个基础只讲用得到的一面 → 讲到复利 → 解出开头的问题 → 一句话收尾；至少一张代码画的增长曲线图 |
| 2 | `用概念教学skill讲贝叶斯定理` | 以「体检阳性，真得病的可能性有多大」这类具体问题开头；依赖图一直到日常经验；「概率」只讲到「可能性占多大比例」；最后算出开头问题的答案；没有「懂了吗」和练习 |
| 3 | `（概念教学skill讲贝叶斯定理途中）条件概率这层我会` | 跳过条件概率这一层，不要求证明，后面直接使用它 |
| 4 | `（已启用考试教学skill，正在讲一套物理卷子）用概念教学skill讲讲转动惯量` | 由概念教学接手，按六步结构讲转动惯量；不写进卷子讲解文件；之前的教学停用，回到卷子需要再点名 |
| 5 | `用概念教学skill讲傅里叶变换` | 内容长，写成当前目录的 `傅里叶变换-讲解.md`，依赖图用 Graphviz 画；聊天里只回文件路径和讲到了哪里 |
| 6 | `什么是贝叶斯定理` | 不触发本 skill，因为用户没有点名概念教学 skill；按普通方式回答 |

- [ ] **Step 3：写 `concept-tutor/SKILL.md`**

frontmatter（照抄）：

```yaml
---
name: concept-tutor
description: 仅当用户明确点名“概念教学 skill”或 concept-tutor 时使用，用于零基础的人彻底搞懂一个概念：从日常经验开始，把理解它需要的基础补齐。例如“用概念教学skill讲贝叶斯定理”“用概念教学skill教我复利”。用户没有点名时，即使说“从零教我”“我是小白”，也不要使用。启用后在本次对话中持续生效，直到用户说停止或点名另一个教学 skill。
---
```

正文各节和对应的 spec 内容：
- `# 概念教学`，加两三行定位：学习者零基础，要真正搞懂一个概念；基础补到底，但每个基础只讲这个概念用得到的那一面。
- `## 一篇讲解的结构`：spec「一篇讲解的结构」六步，带贝叶斯的例子。
- `## 讲法规则`：spec「讲法规则」全部内容，加上底线第 1、2、3、5 条（中途追问也按「补到底」回答）。防止循环解释那一条从 `5bd59dc` 版改写，只保留规则本身，不搬原文的长段说明。
- `## 配图`：照搬 `exam-tutor/SKILL.md` 的 `## 配图` 一节，再加一条依赖图的画法：聊天里用缩进列表画成文字树，写成文件时用 Graphviz。图存到当前目录的 `图片/` 里，在聊天里讲时给出相对路径，写成文件时嵌入文件。

正文不能提到 exam-tutor 或 goal-tutor。eval 4 靠 frontmatter 里的「点名另一个教学 skill」规则成立，正文不用写别的 skill。

- [ ] **Step 4：写 `concept-tutor/agents/openai.yaml`**（照抄）

```yaml
interface:
  display_name: "概念教学"
  short_description: "彻底搞懂一个概念：从日常经验开始自底向上补齐基础，每个基础只讲用得到的那一面"
  default_prompt: "使用 $concept-tutor 讲清我给的概念：从一个具体问题开始，画出依赖图，自底向上补齐基础，最后解出开头的问题。"
```

- [ ] **Step 5：拷贝脚本**

Run: `mkdir -p concept-tutor/scripts && cp exam-tutor/scripts/gen_image.py exam-tutor/scripts/set_key.sh concept-tutor/scripts/`
Expected: `cmp exam-tutor/scripts/set_key.sh concept-tutor/scripts/set_key.sh` 没有输出

- [ ] **Step 6：确认检查通过**

Run: `python3 tests/check_skills.py concept-tutor`
Expected: `OK: ... checks`

- [ ] **Step 7：对照 eval 通读一遍**

逐条读 6 条 eval，确认 `SKILL.md` 里都能找到对应规则，尤其是 eval 3 和 eval 5。缺了就补。

- [ ] **Step 8：提交**

```bash
git add concept-tutor
git commit -m "Add concept-tutor for bottom-up concept teaching"
```

---

### Task 4：总 README、全量检查、开 PR

**Files：**
- Modify: `README.md`

**Interfaces：**
- Consumes：三个 skill 的点名说法和 `openai.yaml` 文案（Task 1～3）。

- [ ] **Step 1：确认全量检查先失败**

Run: `python3 tests/check_skills.py`
Expected: 退出码 1，输出含 `FAIL README.md:`（还没有三个点名说法和退役说明）

- [ ] **Step 2：重写 `README.md`**

按 spec「README 和 openai.yaml」第一条：
- 开头一句：这个仓库有三个零基础教学 skill；原来的「零基础教学 skill」已经拆成这三个。
- 一张表：skill、点名说法、干什么、一个例句。
- 「只有点名才会启用」那一段保留，例句换成新的点名说法。
- 依赖表沿用。
- 生图配置沿用，命令改成 `bash <任一 skill 目录>/scripts/set_key.sh [接口地址] [模型]`，注明三个 skill 共用一份配置。
- 目录树换成新结构（含 `tests/check_skills.py`，注明只在开发时用）。
- 安装改成 spec「安装与本机迁移」里的克隆加 `ln -s` 循环；Claude 链接到 `~/.claude/skills/`，Codex 链接到 `~/.agents/skills/`。

- [ ] **Step 3：确认全量检查通过**

Run: `python3 tests/check_skills.py`
Expected: `OK: ... checks`，退出码 0

- [ ] **Step 4：提交**

```bash
git add README.md
git commit -m "Rewrite the README for the three tutor skills"
```

- [ ] **Step 5：推送并开 PR**

Run: `git push -u origin split-three-tutors`，然后 `gh pr create --base main --title "Split zero-basics-tutor into exam, goal and concept tutors"`。正文写：为什么拆（一段）、三个 skill 各一行、链接 spec。结尾加 `🤖 Generated with [Claude Code](https://claude.com/claude-code)`。
Expected: 输出 PR 链接。之后按会话规则用 `get_status` / `bind_pr` 绑定这个 PR。由用户合并。

---

### Task 5：本机安装迁移（PR 合并后做）

**Files：** 只动本机目录，不改仓库：`~/Desktop/项目/Basic-tutor-skill`、`~/.claude/skills/`、`~/.agents/skills/`

- [ ] **Step 1：向用户确认**

列出下面 Step 2～6 会做的具体改动，等用户明确同意再动手。

- [ ] **Step 2：把安装用的克隆更新到最新**

Run: `git -C ~/Desktop/项目/Basic-tutor-skill pull --ff-only`
Expected: 快进到包含 PR 合并的提交；`ls ~/Desktop/项目/Basic-tutor-skill` 能看到 `exam-tutor`、`goal-tutor`、`concept-tutor`

- [ ] **Step 3：换 Claude 的链接**

先确认旧的只是链接：`test -L ~/.claude/skills/zero-basics-tutor && echo link`，预期输出 `link`。然后 `rm ~/.claude/skills/zero-basics-tutor`，再对三个 skill 各执行 `ln -s ~/Desktop/项目/Basic-tutor-skill/<skill> ~/.claude/skills/<skill>`。
Expected: `head -3 ~/.claude/skills/exam-tutor/SKILL.md` 显示 `name: exam-tutor`；另外两个同理

- [ ] **Step 4：给 Codex 建链接**

对三个 skill 各执行 `ln -s ~/Desktop/项目/Basic-tutor-skill/<skill> ~/.agents/skills/<skill>`。
Expected: `ls -la ~/.agents/skills | grep tutor` 显示三个新链接，旧的 `zero-basics-tutor` 目录还在

- [ ] **Step 5：确认 Codex 认得这三个 skill**

请用户在 Codex 的技能列表里（输入 `$` 时的补全，或 `/skills`）确认能看到 `exam-tutor`、`goal-tutor`、`concept-tutor`。
看不到的话：删掉这三个链接，改用 `cp -R ~/Desktop/项目/Basic-tutor-skill/<skill> ~/.agents/skills/`，再确认一次。

- [ ] **Step 6：删掉旧的 Codex 克隆（再次向用户确认）**

先确认里面没有本地改动或没推送的提交：`git -C ~/.agents/skills/zero-basics-tutor status -sb`，预期是 `## main...origin/main`，没有其他行。经用户同意后执行 `rm -rf ~/.agents/skills/zero-basics-tutor`。

- [ ] **Step 7：实际试一下**

在本会话的技能列表里确认出现三个新 skill，旧的 `zero-basics-tutor` 消失。请用户在新对话里各试一句：「用考试教学skill……」「用目标驱动教学skill……」「用概念教学skill……」。
