from pathlib import Path
from runpy import run_path
import sys


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    tool = root.parent / "game-terms/scripts/terms.py"
    if not tool.is_file():
        sys.exit("缺少同级 game-terms 查询工具，请保留套件目录结构。")
    run_path(str(tool))["run"](root)
