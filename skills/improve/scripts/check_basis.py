from argparse import ArgumentParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


def check(page, archive):
    fenced = None
    for number, line in enumerate(page.read_text(encoding="utf-8").splitlines(), 1):
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if marker:
            if not fenced:
                fenced = marker[1]
            elif marker[1].startswith(fenced):
                fenced = None
            continue
        if fenced:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        for match in re.finditer(r"(?<![!\\])\[验收依据\]\(([^()\s]+)\)", line):
            link = urlsplit(match[1])
            if link.scheme or link.netloc or not link.path:
                continue
            target = (page.parent / unquote(link.path)).resolve()
            if target.is_relative_to(archive):
                yield f"{page}:{number} 验收依据指向归档目录 {match[1]}"
            elif not target.is_file():
                yield f"{page}:{number} 验收依据文件不存在 {match[1]}"


if __name__ == "__main__":
    parser = ArgumentParser(description="检查指定在办文档中的本地验收依据链接")
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("pages", type=Path, nargs="+")
    args = parser.parse_args()
    if not args.archive.is_dir() or not all(p.is_file() for p in args.pages):
        parser.error("请指定已有的归档目录和在办文件")
    errors = [error for page in args.pages for error in check(page, args.archive.resolve())]
    for error in errors:
        print(error)
    raise SystemExit(int(bool(errors)))
