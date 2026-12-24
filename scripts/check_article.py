#!/usr/bin/env python3
"""发布前自检 daily-YYYY-MM-DD.md（把规则里能机器检查的部分自动化）。

用法：
    python3 check_article.py /home/user/astro-blog/src/content/posts/daily-2026-12-19.md

退出码：0 = 全部通过（可能有 WARN）；1 = 有 FAIL，按提示改稿后重跑。
脚本只做“体检”，排比、论点是否有对手、机制链是否成立等仍须人工逐条自检。
"""
import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    from PIL import Image
except ImportError:  # 没有 Pillow 也要能跑文字检查
    Image = None

BANNED = [
    # 自我加冕类
    "深刻", "本质", "底层逻辑", "降维", "闭环",
    # 陈词 / 过程叙述
    "这让我想到", "不禁感慨", "值得一提的是", "所以呢", "然后我又", "接着我又",
    # 无来源概括
    "很多人", "往往", "一般来说", "一般而言", "众所周知", "显而易见",
    # 正确的废话
    "要重视", "要平衡", "因人而异",
]
TITLE_RE = re.compile(r"^(\d{4}) 年 ([1-9]|1[0-2]) 月 ([1-9]|[12]\d|3[01]) 日$")
SLUG_RE = re.compile(r"^daily-(\d{4}-\d{2}-\d{2})\.md$")
PRIVACY_FAIL = [
    (re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"), "疑似手机号"),
    (re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}"), "疑似 GitHub Token"),
    (re.compile(r"sk-[A-Za-z0-9]{20,}"), "疑似 API Key"),
    (re.compile(r"BEGIN [A-Z ]*PRIVATE KEY"), "疑似私钥"),
]
PRIVACY_WARN = [
    (re.compile(r"[A-Za-z]:\\\\|[A-Za-z]:\\"), "疑似 Windows 本地路径"),
    (re.compile(r"/(?:home|Users)/[A-Za-z0-9_.-]+"), "疑似本机绝对路径"),
]


def han_count(text: str) -> int:
    return len(re.findall(r"[\u4e00-\u9fff]", text))


def parse_frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    fm = {}
    for line in parts[1].strip("\n").splitlines():
        if ":" in line and not line.startswith((" ", "\t", "#")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm, parts[2]


def detect_list(value: str):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1]
        return [x.strip().strip('"').strip("'") for x in inner.split(",") if x.strip()]
    return []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("post", help="src/content/posts/daily-YYYY-MM-DD.md 的路径")
    ap.add_argument("--repo", default=None,
                    help="博客仓库根目录；默认取该文件向上找到的第一个含 public/ 的目录")
    args = ap.parse_args()

    path = Path(args.post).resolve()
    name = path.name
    m = SLUG_RE.match(name)
    if not m:
        sys.exit(f"FAIL 文件名不是 daily-YYYY-MM-DD.md：{name}")
    date_str = m.group(1)
    try:
        d = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        sys.exit(f"FAIL 文件名里的日期不合法：{date_str}")

    repo = Path(args.repo).resolve() if args.repo else path
    while repo != repo.parent and not (repo / "public").is_dir():
        repo = repo.parent

    raw = path.read_text(encoding="utf-8")
    fails, warns, notes = [], [], []

    fm, body = parse_frontmatter(raw)
    if fm is None:
        sys.exit("FAIL frontmatter 缺失或格式错误（需要以 --- 开头的三行块）")
    body = body.strip()

    # ---------- frontmatter ----------
    title = fm.get("title", "")
    expect_title = f"{d.year} 年 {d.month} 月 {d.day} 日"
    if not TITLE_RE.match(title) or title != expect_title:
        fails.append(f"title 必须恰好是「{expect_title}」，现在是「{title}」")
    if not fm.get("description"):
        fails.append("缺少 description")
    elif len(fm["description"]) > 140:
        warns.append(f"description 偏长（{len(fm['description'])} 字符），最好一句话钩子")
    if fm.get("pubDate") != date_str:
        fails.append(f"pubDate 必须写 {date_str}，现在是「{fm.get('pubDate', '')}」")
    if "updatedDate" in fm:
        notes.append(f"带 updatedDate：{fm['updatedDate']}")
    tags = detect_list(fm.get("tags", ""))
    if not (1 <= len(tags) <= 3):
        fails.append(f"tags 必须 1–3 个，现在解析到 {len(tags)} 个：{tags}")
    else:
        notes.append("tags: " + " / ".join(tags))

    hero = fm.get("heroImage", "")
    if hero:
        expect_hero = f"/images/covers/daily-{date_str}.jpg"
        if hero != expect_hero:
            fails.append(f"heroImage 应为 {expect_hero}，现在是 {hero}")
        cover_path = repo / "public" / f"images/covers/daily-{date_str}.jpg"
        if not cover_path.is_file():
            fails.append(f"heroImage 指向的封面不存在：{cover_path}")
        elif Image is not None:
            try:
                im = Image.open(cover_path)
                if im.size != (1600, 1000) or im.format != "JPEG":
                    fails.append(f"封面应为 1600x1000 JPEG，实际 {im.size} {im.format}")
                else:
                    notes.append(f"封面 {im.size[0]}x{im.size[1]} JPEG {cover_path.stat().st_size:,} 字节")
            except Exception as e:  # noqa: BLE001
                fails.append(f"封面打不开：{e}")
        else:
            notes.append("未安装 Pillow，跳过封面尺寸检查")
    else:
        warns.append("frontmatter 没有 heroImage —— 只有配图生成失败时才允许跳过封面")

    # ---------- 正文硬指标 ----------
    n = han_count(body)
    notes.append(f"正文汉字数：{n}（要求 1800–3000）")
    if not (1800 <= n <= 3000):
        fails.append(f"正文汉字数 {n} 不在 1800–3000 区间")

    # 开头第一段（中心论点应在 120 字内一句话给出）
    first_para = next((p.strip() for p in body.split("\n\n") if p.strip()), "")
    first_han = han_count(first_para)
    if first_han > 120:
        fails.append(f"开头第一段 {first_han} 字 > 120：中心论点必须在 120 字内一句话给出")
    else:
        notes.append(f"开头第一段 {first_han} 字")

    # 章节拆分
    blocks = re.split(r"(?m)^## ", "\n" + body)
    sections = []
    for b in blocks[1:]:
        title_line, _, rest = b.partition("\n")
        sections.append((title_line.strip(), rest.strip()))

    def is_rebuttal(t):
        return bool(re.search(r"对方|反驳|异议|反对", t))

    def is_closing(t):
        return bool(re.search(r"结语|结论|照做|复用", t))

    main_secs = [s for s in sections if not is_rebuttal(s[0]) and not is_closing(s[0])]
    rebut = [s for s in sections if is_rebuttal(s[0])]
    closing = [s for s in sections if is_closing(s[0])]

    if not (2 <= len(main_secs) <= 4):
        fails.append(f"主体小节应为 2–4 节（不含反驳段与结语），现在 {len(main_secs)} 节")
    else:
        notes.append(f"主体 {len(main_secs)} 节")
    if not rebut:
        fails.append("没有找到反驳段（建议以「## 假如对方是对的」命名）")
    else:
        rb = rebut[-1][1]
        if "如果对方是对的" not in rb.replace(" ", ""):
            warns.append("反驳段里没看到「如果对方是对的，会是什么样」这句式（人工确认是否先写了对方版本）")
        notes.append(f"反驳段 {han_count(rb)} 字")
    if not closing:
        fails.append("没有找到结语段（建议「## 结语：四条今天就能照做的」）")
    else:
        ct = closing[-1][1]
        items = re.findall(r"(?m)^\*\*[^*]+\*\*", ct)
        if not (3 <= len(items) <= 4):
            fails.append(f"结语应为 3–4 条以 **粗体** 开头的可照做动作，现在识别到 {len(items)} 条")
        else:
            notes.append(f"结语 {len(items)} 条")

    # 每节：现象段（标题后第一段）不超过 1/4
    for t, rest in main_secs:
        paras = [p for p in rest.split("\n\n") if p.strip()]
        sec_n = han_count(rest)
        if paras and sec_n:
            share = han_count(paras[0]) / sec_n
            tag = "OK" if share <= 0.25 else "WARN"
            notes.append(f"[{tag}] 「{t[:18]}…」现象段占 {share:.0%}（上限 25%，{sec_n} 字）")
            if share > 0.25:
                warns.append(f"「{t}」第一段占该节 {share:.0%}，超过 1/4，需删现象或补机制")

    # 小标题：不许时间词、不许「关于…」「…的思考」
    for t, _ in sections:
        if re.match(r"^(关于|有关)", t) or t.endswith(("的思考", "的随想")):
            fails.append(f"小标题是空壳标题：「{t}」")
        if re.search(r"上午|下午|凌晨|早晨|晚上|昨晚|今晨", t):
            fails.append(f"小标题含时间词：「{t}」")

    # ---------- 语言禁令 ----------
    hits = [w for w in BANNED if w in body]
    if hits:
        fails.append("命中禁用词：" + "、".join(hits))
    if "——" in body and body.count("——") > 8:
        warns.append(f"破折号用了 {body.count('——')} 次，检查是否排比/腔调过重")

    # ---------- 证据密度（粗算） ----------
    nums = re.findall(r"\d+(?:[.,:]\d+)*\s*(?:%|％|字|行|次|个|张|条|秒|分钟|小时|天|元|W|GB|MB|KB|KB|字节)?", body)
    nums = [x.strip() for x in nums if x.strip()]
    quotes = re.findall(r"「[^」]{2,40}」", body)
    evidence = set(nums) | set(quotes)
    ev_n = len(evidence)
    notes.append(f"证据点（数字/引语去重粗算）：{ev_n} 个（要求 ≥5）")
    if ev_n < 5:
        fails.append("可核对的具体数字或原话少于 5 处")

    # ---------- 隐私扫描 ----------
    for rx, label in PRIVACY_FAIL:
        if rx.search(raw):
            fails.append(f"疑似隐私/密钥：{label}，必须删除")
    for rx, label in PRIVACY_WARN:
        if rx.search(body):
            warns.append(f"{label} 出现在正文里，确认不是完整本地路径/敏感位置")

    # ---------- 输出 ----------
    print(f"== {name} ==")
    for x in notes:
        print("  INFO", x)
    for x in warns:
        print("  WARN", x)
    for x in fails:
        print("  FAIL", x)
    print("结论：" + ("FAIL（有 %d 项必须修改，改完重跑）" % len(fails) if fails else "PASS（机器检查全过；人工自检 7 条仍要逐条过）"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()