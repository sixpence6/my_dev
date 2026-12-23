import re
import sys
from pathlib import Path

import yaml


def check(root):
    root = root.resolve()
    entries = set(root.glob("*/SKILL.md"))
    pending = [root / "dev/SKILL.md"]
    seen = set()
    while pending:
        path = pending.pop()
        if path in seen:
            continue
        seen.add(path)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError(f"Invalid skill link: {path}")
        if path.suffix != ".md":
            continue
        source = path.read_text(encoding="utf-8")
        if path in entries:
            meta = yaml.safe_load(source.split("---", 2)[1])
            ui = yaml.safe_load((path.parent / "agents/openai.yaml").read_text(encoding="utf-8"))
            if meta["name"] != path.parent.name or not meta["description"].strip():
                raise ValueError(f"Bad metadata: {path}")
            if meta["disable-model-invocation"] is not True or ui["policy"]["allow_implicit_invocation"] is not False:
                raise ValueError(f"Expected explicit invocation: {path}")
        for link in re.findall(r"\]\(([^)]+)\)", source):
            target = link.split("#")[0]
            if target and "://" not in target:
                pending.append((path.parent / target).resolve())
    if entries - seen:
        raise ValueError(f"Unreachable skills: {entries - seen}")
    print(f"{root}: {len(entries)} skills, {len(seen)} reachable files")


if __name__ == "__main__":
    for folder in sys.argv[1:] or [Path(__file__).resolve().parents[1] / "skills"]:
        check(Path(folder))
