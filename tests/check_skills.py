#!/usr/bin/env python3
"""Structure check for the three tutor skills in this repository.

Usage:
  python3 tests/check_skills.py              # all three skills + cross-skill + README
  python3 tests/check_skills.py exam-tutor   # only the listed skills

Prints "OK: <n> checks" and exits 0 when everything passes; otherwise prints
one "FAIL <target>: <reason>" line per failure and exits 1. Standard library only.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKILLS = {
    "exam-tutor":    {"call": "考试教学 skill",     "display": "考试教学"},
    "goal-tutor":    {"call": "目标驱动教学 skill", "display": "目标驱动教学"},
    "concept-tutor": {"call": "概念教学 skill",     "display": "概念教学"},
}
REQUIRED_PHRASES = {
    "exam-tutor":    ["讲题", "按课件做学习文档", "讲到能看懂这一处就停"],
    "goal-tutor":    ["学习进度.md", "我讲、你做", "我做、你看", "报错", "已完成",
                      # 审查 I1：未完成的进度和用户说的新目标不同
                      "和用户这次说的目标不同",
                      # 审查 I2：进度文件放哪和去哪找要一致
                      "打开对话的目录",
                      # 审查 I3：不能读写文件时的进度
                      "不能读写文件时"],
    "concept-tutor": ["依赖图", "这层我会", "-讲解.md", "Graphviz",
                      # 审查 I3：不能写文件时
                      "不能写文件时",
                      # 审查 I4：聊天里可以分几条回复
                      "分几条回复",
                      # 审查 M7（上调）：整门学科的请求
                      "一整门学科"],
}
FORBIDDEN_PHRASES = {
    "exam-tutor": ["问题阶梯"],
    # 审查 I2：不再放在“项目目录”
    "goal-tutor": ["在项目目录放"],
    # 审查 I4：层数不再作为写文件的条件
    "concept-tutor": ["依赖图超过三层"],
}
# 审查 M2（上调）：README 安装命令要可照做
README_REQUIRED = ["mkdir -p", "绝对路径"]
RETIRED_NAMES = ["零基础教学 skill", "零基础教学skill"]
SHARED_SCRIPTS = ["scripts/gen_image.py", "scripts/set_key.sh"]
OLD_ROOT_ITEMS = ["SKILL.md", "agents", "evals", "scripts"]


class Checker:
    def __init__(self):
        self.count = 0
        self.failures = []

    def check(self, ok, target, reason):
        self.count += 1
        if not ok:
            self.failures.append(f"FAIL {target}: {reason}")
        return ok


def frontmatter(text):
    """Return the lines between the first two '---' lines, or None."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            return lines[1:i]
    return None


def check_skill(c, skill):
    info = SKILLS[skill]
    base = ROOT / skill
    skill_md = base / "SKILL.md"
    if not c.check(skill_md.is_file(), skill, "SKILL.md 不存在"):
        return
    text = skill_md.read_text(encoding="utf-8")

    fm = frontmatter(text)
    if c.check(fm is not None, skill, "SKILL.md 没有 frontmatter"):
        c.check(f"name: {skill}" in fm, skill, f"frontmatter 缺少 name: {skill}")
        desc = next((l for l in fm if l.startswith("description:")), "")
        for needle in (info["call"], skill, "从零教我"):
            c.check(needle in desc, skill, f"description 缺少「{needle}」")

    for phrase in REQUIRED_PHRASES[skill]:
        c.check(phrase in text, skill, f"SKILL.md 缺少「{phrase}」")
    for phrase in FORBIDDEN_PHRASES[skill] + RETIRED_NAMES:
        c.check(phrase not in text, skill, f"SKILL.md 不应出现「{phrase}」")
    for other in SKILLS:
        if other != skill:
            c.check(other not in text, skill, f"SKILL.md 不应引用 {other}")

    yaml_path = base / "agents" / "openai.yaml"
    if c.check(yaml_path.is_file(), skill, "agents/openai.yaml 不存在"):
        y = yaml_path.read_text(encoding="utf-8")
        c.check(f'display_name: "{info["display"]}"' in y, skill,
                f'openai.yaml 缺少 display_name: "{info["display"]}"')
        c.check(f"${skill}" in y, skill, f"openai.yaml 缺少 ${skill}")

    evals_path = base / "evals" / "evals.json"
    if c.check(evals_path.is_file(), skill, "evals/evals.json 不存在"):
        try:
            data = json.loads(evals_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            c.check(False, skill, f"evals.json 解析失败：{e}")
            data = None
        if data is not None:
            evals = data.get("evals", [])
            c.check(data.get("skill_name") == skill, skill, f"evals.json 的 skill_name 不是 {skill}")
            c.check(len(evals) >= 4, skill, f"evals 只有 {len(evals)} 条，至少要 4 条")
            ids = [e.get("id") for e in evals]
            c.check(len(ids) == len(set(ids)), skill, "evals 的 id 有重复")
            call_nospace = info["call"].replace(" ", "")
            non_trigger = [e for e in evals if "不触发" in e.get("expected_output", "")]
            c.check(len(non_trigger) >= 1, skill, "evals 缺少「不触发」用例")
            for e in evals:
                if e in non_trigger:
                    continue
                c.check(call_nospace in e.get("prompt", ""), skill,
                        f"eval {e.get('id')} 的 prompt 没有点名「{call_nospace}」")

    for rel in SHARED_SCRIPTS:
        c.check((base / rel).is_file(), skill, f"{rel} 不存在")


def check_cross(c):
    ref = ROOT / "exam-tutor"
    for skill in SKILLS:
        if skill == "exam-tutor":
            continue
        for rel in SHARED_SCRIPTS:
            a, b = ref / rel, ROOT / skill / rel
            same = a.is_file() and b.is_file() and a.read_bytes() == b.read_bytes()
            c.check(same, skill, f"{rel} 与 exam-tutor 的不一致")
    for item in OLD_ROOT_ITEMS:
        c.check(not (ROOT / item).exists(), "root", f"根目录不应再有 {item}")

    readme = ROOT / "README.md"
    if c.check(readme.is_file(), "README.md", "不存在"):
        text = readme.read_text(encoding="utf-8")
        for info in SKILLS.values():
            c.check(info["call"] in text, "README.md", f"缺少「{info['call']}」")
        c.check("零基础教学 skill" in text, "README.md", "缺少「零基础教学 skill」已拆分的说明")
        for phrase in README_REQUIRED:
            c.check(phrase in text, "README.md", f"安装说明缺少「{phrase}」")
        c.check("~/.claude/skills/zero-basics-tutor" not in text, "README.md",
                "仍有旧安装路径 ~/.claude/skills/zero-basics-tutor")


def main(argv):
    targets = argv or list(SKILLS)
    unknown = [t for t in targets if t not in SKILLS]
    if unknown:
        print(f"未知的 skill：{', '.join(unknown)}；可选：{', '.join(SKILLS)}", file=sys.stderr)
        return 2
    c = Checker()
    for skill in targets:
        check_skill(c, skill)
    if not argv:
        check_cross(c)
    if c.failures:
        print("\n".join(c.failures))
        return 1
    print(f"OK: {c.count} checks")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
