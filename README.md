# zero-basics-tutor（零基础教学）

这个仓库有三个零基础教学 skill，按用途分开。原来的「零基础教学 skill」已经拆成下面这三个，不再单独存在。

三个都把学习者当成零基础：陌生词第一次出现时就地解释，不出题考查，不问“懂了吗”，答案直接给，能画图就画图。不同的是用途，以及基础补到多深。

| skill | 点名说法 | 干什么 | 基础补到哪 | 例句 |
|---|---|---|---|---|
| `exam-tutor` | 考试教学 skill | 为小测、期中、期末临时学：讲卷子，按课件做章节学习文档 | 补到能做这道题 | 用考试教学skill讲一下 `大学物理C卷子/2024-2025学年下学期期末.md` |
| `goal-tutor` | 目标驱动教学 skill | 带着一步步把一个项目做成；“带我入门某门学科”也在这里，先定一个小目标 | 补到能做这一步 | 用目标驱动教学skill带我做一个记账小程序 |
| `concept-tutor` | 概念教学 skill | 彻底搞懂一个概念，从日常经验开始自底向上讲 | 补到底，但每个基础只讲用得到的那一面 | 用概念教学skill讲贝叶斯定理 |

## 怎么用

只有点名才会启用，例如：

> 用概念教学skill讲贝叶斯定理

说“从零教我”“我是小白”，或者说旧名字“零基础教学 skill”，都不会触发。启用后在本次对话中一直有效，直到你说停止，或点名另一个教学 skill（由后点名的接手）。

- **考试教学：** 讲卷子时一题一节，结构是“原题 → 要用到的知识 → 一步步解 → 答案（对照参考答案）”。按课件做学习文档时一章一份，分“会考的内容”和“剩下的部分”两部分。
- **目标驱动教学：** 开始时先定目标，再选动手方式：“我讲、你做”或“我做、你看”。遇到报错先讲报错的意思再给改法。进度记在打开对话的那个目录里的 `学习进度.md`，下次在同一个目录打开对话就能接着做。
- **概念教学：** 从一个具体问题开始，画出依赖图，从最底层往上讲，最后解出开头的问题。哪一层你已经会，说“这层我会”就跳过。内容长时写成 `<概念名>-讲解.md`。

## 依赖

| 用途 | 需要 |
|---|---|
| 精确图 | [uv](https://docs.astral.sh/uv/)（自动临时安装 matplotlib）、Noto Sans CJK 字体 |
| 流程图、依赖图、本章地图 | Graphviz（`dot`） |
| 读课件 PDF、截原图 | poppler（`pdftotext`、`pdftoppm`） |
| 示意插画 | 一个 OpenAI 兼容的生图接口 |

配置生图接口：在任意一个 skill 目录下运行下面的命令，按提示粘贴 key（输入时不显示）。配置存进 `~/.config/zero-basics-tutor/env`，权限为只有自己能读，三个 skill 共用这一份配置。

```bash
bash <任一 skill 目录>/scripts/set_key.sh [接口地址] [模型]
```

默认接口是 `https://api.supergpt.dev/v1`，默认模型是 `gpt-image-2.6-sunburst`。也可以用同名环境变量 `OPENAI_API_KEY`、`OPENAI_BASE_URL`、`IMAGE_MODEL` 覆盖。

## 目录

```
zero-basics-tutor/
├── exam-tutor/              # 考试教学
│   ├── SKILL.md             # skill 正文
│   ├── agents/openai.yaml   # ChatGPT / Codex 的显示名和默认提示词
│   ├── evals/evals.json     # 测试用例
│   └── scripts/             # gen_image.py（生图）、set_key.sh（保存生图 key）
├── goal-tutor/              # 目标驱动教学，结构同上
├── concept-tutor/           # 概念教学，结构同上
├── tests/check_skills.py    # 结构检查，只在开发时用
└── docs/superpowers/        # 设计文档和实现计划
```

三个 skill 文件夹各自完整，可以单独拷走使用；`scripts/` 里的两个脚本三份完全相同，改动时三份一起改，`python3 tests/check_skills.py` 会检查。

## 安装

先克隆仓库，再把三个 skill 文件夹分别链接进技能目录。下面的 `<放仓库的位置>` 要写绝对路径（例如 `/Users/你的用户名/src/zero-basics-tutor`），写相对路径的话链接会失效。技能目录里如果已经有同名文件夹，先把它移走。

```bash
git clone https://github.com/Fingxing2025/zero-basics-tutor.git <放仓库的位置>
```

Claude：

```bash
mkdir -p ~/.claude/skills
for s in exam-tutor goal-tutor concept-tutor; do ln -s "<放仓库的位置>/$s" ~/.claude/skills/$s; done
```

Codex：

```bash
mkdir -p ~/.agents/skills
for s in exam-tutor goal-tutor concept-tutor; do ln -s "<放仓库的位置>/$s" ~/.agents/skills/$s; done
```

以后更新只需在仓库里 `git pull`。
