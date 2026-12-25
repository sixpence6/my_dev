import argparse
import json
import math
import os
from pathlib import Path
import re
from runpy import run_path
import sys
import tempfile
import unicodedata
from collections import Counter
from functools import lru_cache


ROOT = Path(__file__).resolve().parents[1]
FOLDER = Path.home() / ".dev-skills"


def key(value):
    text = unicodedata.normalize("NFKC", value).casefold()
    return re.sub(r"[\s\-‐‑–—_·]+", "", text)


def clean(value):
    if not isinstance(value, str) or not key(value) or not value.isprintable():
        raise ValueError("各字段应为非空的单行文字")
    return value.strip()


def names(row):
    return [row["zh"], row["en"], *row["aliases"]]


def topics(root=ROOT):
    pages = {}
    for line in (root / "references/terms.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ["):
            continue
        m = re.fullmatch(r"\| \[([^\]]+)\]\(topics/([a-z-]+\.md)\) \| (.+) \|", line)
        if not m or m[1] in pages:
            raise ValueError(f"分类目录项格式错误或重复 {line}")
        pages[m[1]] = m[2]
    if not pages or len(set(pages.values())) != len(pages):
        raise ValueError("分类目录为空或出现重复文件")
    return pages


@lru_cache(maxsize=20)
def read_topic(title, filename, root=ROOT):
    path = root / "references/topics" / filename
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "# " + title:
        raise ValueError(f"分类标题与目录不符 {filename}")
    rows = []
    for line in lines:
        if not line.startswith("|") or line.startswith(("| 中文术语 |", "| --- |")):
            continue
        zh, en, hints, meaning, example = map(clean, line.strip("|").split("|"))
        rows.append(dict(zh=zh, en=en, aliases=list(map(clean, hints.split("、"))),
                         meaning=meaning, example=example, category=title))
    if not rows:
        raise ValueError(f"分类中没有词条 {title}")
    return rows


def library(root=ROOT):
    rows = [row for title, filename in topics(root).items() for row in read_topic(title, filename, root)]
    index(rows)
    return rows


def build_lookup(root=ROOT):
    rows = library(root)
    data = "".join("\t".join((r["category"], r["zh"], r["en"], "、".join(r["aliases"]))) + "\n"
                   for r in rows)
    (root / "references/lookup.tsv").write_text(data, encoding="utf-8", newline="\n")
    return len(rows)


def read_lookup(pages, root=ROOT):
    rows = []
    for line in (root / "references/lookup.tsv").read_text(encoding="utf-8").splitlines():
        category, zh, en, hints = line.split("\t")
        rows.append(dict(category=category, zh=zh, en=en, aliases=hints.split("、")))
    if {r["category"] for r in rows} != set(pages):
        raise ValueError("分类目录与查词索引不符，请维护者运行 rebuild-index")
    index(rows)
    return rows


def details(rows, pages, root=ROOT):
    results = []
    for row in rows:
        title = row["category"]
        if "meaning" in row:
            results.append(row)
            continue
        page = read_topic(title, pages[title], root)
        item = next((r for r in page if r["zh"] == row["zh"]), None)
        if not item or item["en"] != row["en"] or not set(item["aliases"]) <= set(row["aliases"]):
            raise ValueError(f"「{title}」的词条与索引不符，请维护者运行 rebuild-index")
        results.append(dict(row, meaning=item["meaning"], example=item["example"]))
    return results


def unique(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("记录中存在重复字段")
    return data


def read_personal(path):
    if FOLDER.resolve() != Path.home().resolve() / FOLDER.name or path.is_symlink():
        raise ValueError("收藏路径已重定向")
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return []
    data = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    if not isinstance(data, list):
        raise ValueError("收藏内容格式错误")
    for item in data:
        fields = {"zh", "en", "aliases", "meaning", "example"}
        if isinstance(item, dict) and "category" in item and path.name == "modeling-terms.json":
            clean(item["category"])
            fields.add("category")
        if not isinstance(item, dict) or set(item) != fields:
            raise ValueError("词条字段错误")
        if not isinstance(item["aliases"], list):
            raise ValueError("别名格式错误")
        for field in [*names(item), item["meaning"], item["example"]]:
            clean(field)
    return data


def index(rows):
    lookup = {}
    qualified = {}
    for row in rows:
        for text in names(row):
            name = key(text)
            if re.fullmatch(r"[a-z0-9]{2,5}\(.+\)", name):
                qualified.setdefault(name.partition("(")[0], set()).add(row["zh"])
            previous = lookup.setdefault(name, row)
            if previous is not row:
                raise ValueError(f"「{text}」同时指向「{previous['zh']}」和「{row['zh']}」，请先区分含义")
    for short, meanings in qualified.items():
        if len(meanings) > 1 and short in lookup:
            raise ValueError(f"「{short}」有多种含义，请改用全称")
    return lookup


def merged(builtins, personal):
    rows = {key(row["zh"]): dict(row, saved=False) for row in builtins}
    for item in personal:
        target = key(item["zh"])
        if target in rows:
            row = rows[target]
            if row["saved"] or key(row["en"]) != key(item["en"]):
                raise ValueError(f"收藏中存在同名或冲突记录「{item['zh']}」")
            row["aliases"] = list(dict.fromkeys(row["aliases"] + item["aliases"]))
            row["saved"] = True
        else:
            rows[target] = dict(item, category=item.get("category", "个人新增"), saved=True)
    return list(rows.values())


def record(builtins, personal, args, pages, root):
    rows = merged(builtins, personal)
    lookup = index(rows)
    match = lookup.get(key(clean(args.term)))
    fields = [args.en, args.meaning, args.example]
    category = getattr(args, "category", None)
    if match:
        if category and category != match["category"]:
            raise ValueError(f"「{match['zh']}」已属于「{match['category']}」，未改分类")
        match = details([match], pages, root)[0]
        if any(v is not None and key(clean(v)) != key(match[k])
               for v, k in zip(fields, ("en", "meaning", "example"))):
            raise ValueError(f"已有「{match['zh']}」，核对后用正式词名收藏或添加别名")
        item = next((p for p in personal if key(p["zh"]) == key(match["zh"])), None)
        if item is None:
            item = {k: match[k] for k in ("zh", "en", "meaning", "example")}
            item["aliases"] = []
            personal.append(item)
    else:
        if any(v is None for v in fields):
            raise ValueError("没找到精确词名。请先查询，新增时提供英文、解释和例句")
        item = dict(zh=clean(args.term), en=clean(args.en), meaning=clean(args.meaning),
                    example=clean(args.example), aliases=[])
        if category:
            item["category"] = category
        personal.append(item)
    known = {key(s) for s in names(match or item)}
    for alias in args.alias:
        value = clean(alias)
        if key(value) not in known:
            item["aliases"].append(value)
            known.add(key(value))
    return index(merged(builtins, personal))[key(item["zh"])]


def locks():
    helper = ROOT.parent / "dev/scripts/write_lock.py"
    if not helper.is_file():
        raise ValueError("写入需要同级 dev/scripts/write_lock.py，请保留套件目录结构。")
    return run_path(str(helper))


def save(builtins, args, pages, root, path):
    read_personal(path)
    with locks()["write_lock"](path):
        personal = read_personal(path)
        original = json.dumps(personal, ensure_ascii=False, indent=2)
        result = record(builtins, personal, args, pages, root)
        updated = json.dumps(personal, ensure_ascii=False, indent=2)
        if updated != original:
            with tempfile.NamedTemporaryFile(dir=FOLDER, delete=False) as out:
                temp = Path(out.name)
            try:
                temp.write_text(updated + "\n", encoding="utf-8")
                if json.dumps(read_personal(path), ensure_ascii=False, indent=2) != original:
                    raise ValueError("收藏在写入前已改变")
                os.replace(temp, path)
            finally:
                temp.unlink(missing_ok=True)
        stored = index(merged(builtins, read_personal(path)))[key(result["zh"])]
        if stored != result:
            raise ValueError("收藏回读不一致")
        return details([stored], pages, root)[0]


def grams(text):
    return {text[i:i + 2] for i in range(len(text) - 1)}


FILLERS = re.compile(r"的时候|时候|一点|这个东西|请问|能不能|解释一下|怎么处理|怎么办|叫什么|是什么|怎么理解|什么意思|[，。！？、,.!?]+")


def fragments(text):
    return {g for part in FILLERS.split(text) for g in grams(part)}


def search(rows, phrase, limit):
    query = key(clean(phrase))
    lookup = index(rows)
    exact = lookup.get(query)
    if exact:
        return [exact]
    short = re.sub(r"^(?:请问|能不能|解释一下|帮我解释一下|我想要|我想让)+", "", query)
    short = re.sub(r"(?:(?:这个)?词?是什么意思|是什么效果|是什么|什么意思|怎么理解|怎么做|叫什么|[?。!])+$", "", short)
    if not short:
        return []
    if short in lookup:
        return [lookup[short]]
    abbreviation = re.fullmatch("[a-z0-9]{2,5}", short)
    if abbreviation:
        options = [r for r in rows if any(key(a).startswith(short + "(") for a in r["aliases"])]
        if options:
            return options[:limit]
    query = short
    parts = fragments(query)
    if not rows or (not parts and len(query) > 1):
        return []
    matches = []
    counts = Counter()
    for row in rows:
        fields = []
        combined = set()
        for i, name in enumerate(names(row)):
            text = key(name)
            if abbreviation and query not in text:
                continue
            common = parts & fragments(text)
            if common or (len(query) == 1 and query in text):
                fields.append((text, common, 1.2 if i < 2 else 1.0))
                combined.update(common)
        if fields:
            counts.update(combined)
            matches.append((row, fields, combined))

    weights = {g: math.log((1 + len(rows)) / n) / math.log1p(len(rows)) for g, n in counts.items()}
    ranked = []
    for row, fields, combined in matches:
        contained = False
        total = sum(weights[g] for g in sorted(combined))
        best = 0
        for text, common, weight in fields:
            local = sum(weights[g] for g in sorted(common))
            bonus = 0
            if query in text or (len(text) >= 3 and text in query):
                contained = True
                bonus = 0.4 * min(len(query), len(text))
            best = max(best, (local + bonus) * weight + 0.65 * (total - local))
        if contained or (len(combined) >= 2 and best >= 1.2):
            ranked.append((best, row))
    ranked.sort(key=lambda item: -item[0])
    if not ranked:
        return []
    return [row for score, row in ranked if score >= ranked[0][0] * 0.35][:limit]


def main(root=ROOT):
    modeling = root != ROOT
    path = FOLDER / ("modeling-terms.json" if modeling else "game-terms.json")
    parser = argparse.ArgumentParser(description="建模术语查询和收藏" if modeling else "游戏术语查询和收藏")
    commands = parser.add_subparsers(dest="action", required=True)
    recover = commands.add_parser("recover-lock", help="确认旧版写入已停止后恢复旧版空锁")
    recover.add_argument("--legacy-stopped", action="store_true", required=True)
    commands.add_parser("topics", help="只列分类名称")
    commands.add_parser("rebuild-index", help="维护内置词表时才重建查词索引")
    browse = commands.add_parser("browse", help="查看一个分类的中英文词名")
    browse.add_argument("category")
    find = commands.add_parser("find")
    find.add_argument("phrase")
    find.add_argument("--limit", type=int, choices=range(1, 21), default=4)
    find.add_argument("--category")
    mine = commands.add_parser("mine")
    for command in (find, mine):
        command.add_argument("--names-only", action="store_true", help="只列词名和分类")
    add = commands.add_parser("save")
    add.add_argument("term")
    add.add_argument("--alias", action="append", default=[])
    if modeling:
        add.add_argument("--category", help="将个人新词归入已有分类")
        mine.add_argument("--category")
    for name in ("en", "meaning", "example"):
        add.add_argument("--" + name)
    args = parser.parse_args()
    if args.action == "recover-lock":
        print(json.dumps(locks()["recover_lock"](path)))
        return
    if args.action == "rebuild-index":
        print(json.dumps({"terms": build_lookup(root)}))
        return
    pages = topics(root)
    if args.action == "topics":
        print(json.dumps(list(pages), ensure_ascii=False))
        return
    category = getattr(args, "category", None)
    if category is not None and category not in pages:
        raise ValueError("找不到该分类，请先用 topics 查看分类全名")
    book = read_lookup(pages, root)
    if args.action == "save":
        results = [save(book, args, pages, root, path)]
    else:
        try:
            rows = book if args.action == "browse" and not modeling else merged(book, read_personal(path))
            index(rows)
        except (OSError, ValueError) as error:
            if args.action not in ("find", "browse"):
                raise
            print(f"收藏不可用，仅查内置库。{error}", file=sys.stderr)
            rows = merged(book, [])
        if category:
            rows = [row for row in rows if row["category"] == category]
        if args.action == "browse":
            results = [dict(zh=r["zh"], en=r["en"]) for r in rows]
        else:
            if args.action == "find":
                results = search(rows, args.phrase, args.limit)
            else:
                results = [r for r in rows if r["saved"]]
            if args.names_only:
                results = [{k: r[k] for k in ("zh", "en", "category")} for r in results]
            else:
                results = details(results, pages, root)
    print(json.dumps(results, ensure_ascii=False, indent=2))


def run(root=ROOT):
    try:
        main(root)
    except FileExistsError:
        sys.exit("收藏被占用或路径冲突，未写入。请先核对现有收藏。")
    except (OSError, ValueError) as exc:
        sys.exit(f"无法完成操作，请核对词条和收藏文件。{exc}")


if __name__ == "__main__":
    run()
