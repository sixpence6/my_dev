import re
import sys
from pathlib import Path

import yaml


HANDOFFS = {
    "dev": {
        "init", "explore", "grilling", "design", "plan", "implement", "verify", "review", "improve",
        "frontend-design", "grill-with-docs", "prototype", "reframe", "sharpen", "game-terms",
        "modeler", "modeling-terms",
    },
    "explore": {"grilling"},
    "init": {"design", "grilling", "verify"},
    "design": {"init", "grilling", "plan", "implement"},
    "plan": {"init", "grilling", "design", "implement"},
    "implement": {"init", "explore", "grilling", "design", "plan", "verify"},
    "verify": {"grilling", "review", "improve"},
    "review": {"grilling", "implement", "verify", "improve"},
    "improve": {"verify"},
    "modeler": {"dev", "modeling-terms", "game-terms"},
}

REQUIRED_LINKS = {
    f"{name}/SKILL.md": {f"{target}/SKILL.md" for target in targets}
    for name, targets in HANDOFFS.items()
}
REQUIRED_LINKS["grilling/SKILL.md"] = {"grilling/references/interview.md"}
REQUIRED_LINKS["game-terms/SKILL.md"] = {"game-terms/references/terms.md", "game-terms/scripts/terms.py"}
REQUIRED_LINKS["modeling-terms/SKILL.md"] = {
    "modeling-terms/references/terms.md", "modeling-terms/scripts/terms.py", "game-terms/scripts/terms.py",
}
REQUIRED_LINKS["modeler/SKILL.md"].update(
    f"modeler/references/{page}.md" for page in ("art", "production", "acceptance", "handoff")
)
REQUIRED_LINKS["dev/SKILL.md"].add("modeler/references/handoff.md")
REQUIRED_LINKS["design/SKILL.md"].add("design/references/architecture.md")
REQUIRED_LINKS["init/SKILL.md"].add("init/references/workspace.md")
REQUIRED_LINKS["plan/SKILL.md"].add("plan/references/slicing.md")
for entry in ("plan", "implement", "verify", "review"):
    REQUIRED_LINKS[f"{entry}/SKILL.md"].add("plan/references/dispatch.md")
for entry in ("dev", "improve"):
    REQUIRED_LINKS[f"{entry}/SKILL.md"].add("improve/references/learning.md")


def check(root):
    root = root.resolve()
    entries = set(root.glob("*/SKILL.md"))
    for src in REQUIRED_LINKS:
        if root / src not in entries:
            raise ValueError(f"Missing entry: {src}")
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
        targets = set()
        for link in re.findall(r"\]\(([^)]+)\)", source):
            target = link.split("#")[0]
            if target and "://" not in target:
                targets.add((path.parent / target).resolve())
        origin = path.relative_to(root).as_posix()
        missing = {dest for dest in REQUIRED_LINKS.get(origin, ()) if root / dest not in targets}
        if missing:
            raise ValueError(f"Missing handoff from {origin}: {sorted(missing)}")
        pending.extend(targets)
    if entries - seen:
        raise ValueError(f"Unreachable skills: {entries - seen}")
    print(f"{root}: {len(entries)} skills, {len(seen)} reachable files")


if __name__ == "__main__":
    for folder in sys.argv[1:] or [Path(__file__).resolve().parents[1] / "skills"]:
        check(Path(folder))
