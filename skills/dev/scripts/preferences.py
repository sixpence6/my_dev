import argparse
import json
import os
from pathlib import Path
import tempfile
import sys
from runpy import run_path


LOCKS = run_path(str(Path(__file__).with_name("write_lock.py")))


OPTIONS = {
    "length": ("short", "normal", "detailed"),
    "language": ("zh", "en", "auto"),
    "tone": ("plain", "formal", "casual"),
    "order": ("conclusion", "steps"),
}


def read(path):
    if path.is_symlink():
        raise ValueError("偏好文件不能是链接")
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return {}
    data = json.loads(raw.decode("utf-8"))
    if not isinstance(data, dict) or any(v not in OPTIONS.get(k, ()) for k, v in data.items()):
        raise ValueError("偏好格式不正确")
    return data


def run(args):
    folder = Path.home() / ".dev-skills"
    path = folder / "preferences.json"
    if folder.resolve() != Path.home().resolve() / folder.name:
        raise ValueError("偏好目录已重定向")
    if args.action == "recover-lock":
        return LOCKS["recover_lock"](path)
    original = read(path)
    if args.action == "show":
        return original
    if args.action == "set" and args.value not in OPTIONS[args.key]:
        raise ValueError("不支持此偏好值")
    if not original and args.action != "set":
        return {}
    with LOCKS["write_lock"](path):
        data = read(path)
        if args.action == "clear":
            if original != data:
                raise ValueError("记录已改变")
            data.clear()
        else:
            if original.get(args.key) != data.get(args.key):
                raise ValueError("该项已改变")
            if args.action == "set":
                data[args.key] = args.value
            else:
                data.pop(args.key, None)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as out:
            temp = Path(out.name)
        try:
            temp.write_text(json.dumps(data, sort_keys=True) + "\n", encoding="utf-8")
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)
        return read(path)


def main():
    parser = argparse.ArgumentParser()
    actions = parser.add_subparsers(dest="action", required=True)
    recover = actions.add_parser("recover-lock", help="确认旧版写入已停止后恢复旧版空锁")
    recover.add_argument("--legacy-stopped", action="store_true", required=True)
    actions.add_parser("show")
    actions.add_parser("clear")
    for action in ("set", "forget"):
        command = actions.add_parser(action)
        command.add_argument("key", choices=OPTIONS)
        if action == "set":
            command.add_argument("value")
    print(json.dumps(run(parser.parse_args()), sort_keys=True))


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        sys.exit(f"无法读取或保存偏好。{error}")
    except OSError as error:
        sys.exit(f"无法读取或保存偏好，保留原记录并检查文件或并发冲突 ({type(error).__name__})")
