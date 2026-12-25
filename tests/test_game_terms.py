import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
if __name__ == "__main__" and len(sys.argv) > 1 and not sys.argv[1].startswith("-"):
    SKILLS = Path(sys.argv.pop(1)).resolve()
SCRIPT = SKILLS / "game-terms" / "scripts" / "terms.py"


class TermCommands(unittest.TestCase):
    script = SCRIPT

    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)
        self.home = self.root / "user"
        self.home.mkdir()
        self.folder = self.home / ".dev-skills"
        self.path = self.folder / (self.script.parents[1].name + ".json")

    def cli(self, *args, fail=False, project="a", user=None, warning="", script=None):
        folder = self.root / project
        folder.mkdir(exist_ok=True)
        home = str(user or self.home)
        env = dict(os.environ, USERPROFILE=home, HOME=home)
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", str(script or self.script), *args],
                                cwd=folder, env=env, capture_output=True, encoding="utf-8")
        self.assertEqual(list(folder.iterdir()), [])
        if fail:
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(result.stderr)
            self.assertNotIn("Traceback", result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        if warning:
            self.assertIn(warning, result.stderr)
        else:
            self.assertFalse(result.stderr)
        return json.loads(result.stdout)

    def observed(self, *args):
        audit = """
import json, runpy, sys
from pathlib import Path
sys.argv = sys.argv[1:]
skill = Path(sys.argv[0]).resolve().parents[1]
base = skill / 'references'
reads = []
def opened(event, args):
    if event == 'open' and isinstance(args[0], str):
        path = Path(args[0])
        if path.is_relative_to(base):
            reads.append(path.relative_to(base).as_posix())
        elif path.is_relative_to(skill.parent) and 'references' in path.parts:
            reads.append(path.relative_to(skill.parent).as_posix())
sys.addaudithook(opened)
runpy.run_path(sys.argv[0], run_name='__main__')
print(json.dumps(reads), file=sys.stderr)
"""
        home = str(self.home)
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", audit, str(self.script), *args],
                                env=dict(os.environ, USERPROFILE=home, HOME=home), cwd=self.root,
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout), json.loads(result.stderr)


class GameTerms(TermCommands):
    def test_progressive_loading(self):
        labels, reads = self.observed("topics")
        self.assertGreaterEqual(len(labels), 20)
        self.assertEqual(reads, ["terms.md"])
        metadata = ["terms.md", "lookup.tsv"]
        terms, reads = self.observed("browse", "体素技术")
        self.assertIn({"zh": "体素切割", "en": "Voxel Cutting"}, terms)
        self.assertTrue(all(set(r) == {"zh", "en"} for r in terms))
        self.assertEqual(reads, metadata)
        candidates, reads = self.observed("find", "切割", "--names-only")
        self.assertTrue({"体素技术", "程序化几何"} <= {r["category"] for r in candidates})
        self.assertEqual(reads, metadata)
        self.assertTrue(all(set(r) == {"zh", "en", "category"} for r in candidates))
        for phrase, expected, page in [
                ("体素切割", "体素切割", "voxels"),
                ("切下来的部分会掉吗", "悬空块分离", "destruction"),
                ("切掉桥墩以后，桥面为什么还悬在半空？", "结构完整性", "destruction"),
                ("切开后能看到木头里面的纹路", "切面材质", "geometry"),
                ("在墙上画个圆把中间取下来", "自由路径切割", "geometry"),
                ("重进游戏洞还在", "持久化破坏", "dynamic-environment"),
                ("挖隧道", "体素地形", "dynamic-environment"),
                ("SDF", "有符号距离场", "geometry"),
                ("Coyote Time", "土狼时间", "movement")]:
            with self.subTest(phrase=phrase):
                results, reads = self.observed("find", phrase)
                self.assertEqual(results[0]["zh"], expected)
                self.assertTrue(results[0]["example"])
                self.assertEqual(reads, metadata + [f"topics/{page}.md"])
        results, reads = self.observed("find", "切割", "--category", "程序化几何")
        self.assertTrue(results)
        self.assertTrue(all(r["category"] == "程序化几何" for r in results))
        self.assertEqual(reads, metadata + ["topics/geometry.md"])
        _, reads = self.observed("find", "FPS")
        self.assertCountEqual(reads, metadata + ["topics/genres.md", "topics/performance.md"])
        self.assertEqual(self.observed("find", "1p2q3r4"), ([], metadata))
        self.assertFalse(self.folder.exists())
        self.cli("browse", "../", fail=True)
        self.cli("find", "切割", "--category", "不存在的分类", fail=True)

    def test_saved_topics_only(self):
        old = [{"zh": "土狼时间", "en": "Coyote Time", "meaning": "旧解释", "example": "旧例子",
                "aliases": ["踩空补跳"]}]
        self.folder.mkdir()
        self.path.write_text(json.dumps(old), encoding="utf-8")
        first = self.path.read_bytes()
        result, reads = self.observed("find", "踩空补跳")
        self.assertTrue(result[0]["saved"])
        self.assertNotEqual(result[0]["meaning"], "旧解释")
        self.assertEqual(reads, ["terms.md", "lookup.tsv", "topics/movement.md"])
        self.assertEqual(first, self.path.read_bytes())
        result, reads = self.observed("save", "体素切割", "--alias", "激光切石头")
        self.assertTrue(result[0]["saved"])
        self.assertEqual(reads, ["terms.md", "lookup.tsv", "topics/voxels.md"])
        self.assertEqual(self.cli("find", "激光切石头"), result)
        result, reads = self.observed("mine", "--names-only")
        self.assertEqual(reads, ["terms.md", "lookup.tsv"])
        self.assertEqual({r["zh"] for r in result}, {"土狼时间", "体素切割"})
        _, reads = self.observed("mine")
        self.assertCountEqual(reads, ["terms.md", "lookup.tsv", "topics/movement.md", "topics/voxels.md"])
        existing = self.path.read_bytes()
        self.cli("save", "体素切割", "--alias", "结构完整性", fail=True)
        self.assertEqual(existing, self.path.read_bytes())

    def test_book(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("terms", SCRIPT)
        terms = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(terms)
        rows = terms.library()
        lookup = terms.index(rows)
        self.assertGreaterEqual(len(rows), 328)
        self.assertGreaterEqual(len({row["category"] for row in rows}), 20)
        pages = terms.topics()
        folder = SCRIPT.parents[1] / "references" / "topics"
        self.assertEqual(set(pages.values()), {p.name for p in folder.glob("*.md")})
        self.assertEqual(terms.read_lookup(pages), [
            {k: r[k] for k in ("category", "zh", "en", "aliases")} for r in rows
        ])
        for row in rows:
            for name in terms.names(row):
                self.assertIs(lookup[terms.key(name)], row)
            self.assertNotEqual(row["meaning"], row["example"])
        print(f"{len(rows)} terms, {len(lookup)} distinct lookup keys")

    def test_find(self):
        cases = {
            "阳光从树叶缝里一束束照下来": "光束",
            "光照到雾里面形成光路": "体积光照",
            "灯光边缘有一圈光晕": "泛光",
            "人物清楚，后面全糊了": "景深",
            "角色不动时清楚，背后的风景是糊的，这叫什么？": "景深",
            "霓虹灯的光晕": "泛光",
            "手柄按了过一会才有反应": "输入延迟",
            "叶子缝里透出来的那一条条阳光": "光束",
            "跑出悬崖一点点还可以起跳": "土狼时间",
            "落地之前先按了跳，到地面马上又弹起": "跳跃缓冲",
            "跳起来还能再跳一次": "二段跳",
            "打中怪物卡一下，挥空不要停": "命中停顿",
            "远处的山动得慢，前面的树动得快": "视差滚动",
            "走路时脚踩在不同高度的台阶上": "反向运动学",
            "走两步镜头别跟过来": "镜头死区",
            "ｆＯｖ": "视场角",
            "bLoOm": "泛光",
            "hit-stop": "命中停顿",
            "对话的时候音乐变小声": "音量闪避",
            "VFX": "视觉特效",
            "SFX": "音效",
            "FPS游戏": "第一人称射击游戏",
            "RPG": "角色扮演游戏",
            "人物和后面的山不同步移动": "视差滚动",
            "风吹草动": "植被风动",
            "Voxel Cutting": "体素切割",
            "在墙上挖个洞": "布尔差集",
            "激光把墙切成两半": "实时网格切割",
            "切开后里面空的怎么办": "切面封口",
            "炸开墙后人还是过不去": "碰撞体重建",
            "切下来的部分掉到地上还能滚动": "刚体分离",
            "Voronoi": "沃罗诺伊碎裂",
            "CSG": "构造实体几何",
            "读档后洞还在": "持久化破坏",
            "地面被砸出坑": "可变形地形",
        }
        for phrase, expected in cases.items():
            with self.subTest(phrase=phrase):
                result = self.cli("find", phrase, "--limit", "1")
                self.assertEqual([r["zh"] for r in result], [expected])
        self.assertEqual({r["zh"] for r in self.cli("find", "FPS是什么意思？")}, {"第一人称射击游戏", "帧率"})
        self.assertEqual(self.cli("find", "1p2q3r4"), [])
        self.assertEqual(self.cli("find", "看不懂的词汇xyz"), [])
        self.assertEqual(self.cli("mine"), [])
        self.assertFalse(self.folder.exists())

    def test_descriptions(self):
        cases = [
            ("跑出平台边缘以后晚一点再按跳还能起跳", "土狼时间"),
            ("打中的那一瞬间双方都停住不动", "命中停顿"),
            ("阳光穿过树叶一束一束地照下来", "光束"),
            ("切掉桥墩以后桥面还悬在半空", "结构完整性"),
            ("过场时画面定格在一瞬间再显示成绩", "冻帧"),
            ("画面定格", "冻帧"),
            ("角色边缘有一圈黑线", "描边"),
            ("角色边缘黑线", "描边"),
            ("人物边缘亮了一圈", "轮廓光"),
            ("角色边缘有一圈亮光", "轮廓光"),
            ("能不能解释一下景深", "景深"),
            ("请问描边怎么做？", "描边"),
            ("水面倒影随着波纹扭曲", "水面反射"),
            ("背包满的时候掉落的物品怎么处理", "背包溢出处理"),
            ("对话的时候音乐变小声", "音量闪避"),
        ]
        for phrase, term in cases:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.cli("find", phrase, "--limit", "1")[0]["zh"], term)

    def test_unrelated_phrases(self):
        for phrase in ("红烧肉怎么做", "明天股票会涨吗", "写一首关于秋天的诗", "怎么申请护照",
                       "帮我算一下房贷", "的时候", "做饭的时候怎么防止油溅出来",
                       "下午开会的时候用什么笔记本", "我说话的时候嗓子疼怎么办",
                       "手肘弯起来的时候瘪进去了", "模型面数太多想变少一点"):
            with self.subTest(phrase=phrase):
                self.assertEqual(self.cli("find", phrase, "--names-only"), [])

    def test_across_projects(self):
        first = self.cli("save", "土狼时间", "--alias", "踩空补跳")[0]
        self.assertTrue(first["saved"])
        self.assertEqual(self.cli("save", "coyote time", project="b"), [first])
        self.assertEqual(self.cli("find", "踩空补跳", project="c"), [first])
        updated = self.cli("save", "踩空补跳", "--alias", "边缘救跳", "--alias", "边缘救跳")
        self.assertEqual(updated[0]["aliases"].count("边缘救跳"), 1)
        self.assertEqual(self.cli("mine"), updated)
        other = self.root / "user2"
        other.mkdir()
        self.assertEqual(self.cli("mine", user=other), [])
        self.assertNotIn("踩空补跳", self.cli("find", "土狼时间", user=other)[0]["aliases"])
        self.assertCountEqual([self.path, self.path.with_suffix(".guard")], self.folder.iterdir())

    def test_existing_freeze_frame(self):
        self.folder.mkdir()
        old = dict(zh="冻帧", en="Freeze Frame", aliases=["冲线定格"], meaning="旧解释", example="旧例子")
        self.path.write_text(json.dumps([old]), encoding="utf-8")
        before = self.path.read_bytes()
        for name in ("冻帧", "Freeze-Frame", "冲线定格"):
            row, = self.cli("find", name)
            self.assertTrue(row["saved"])
            self.assertEqual(row["category"], "镜头与构图")
            self.assertIn("冲线定格", row["aliases"])
        self.assertEqual(before, self.path.read_bytes())

    def test_new_entry(self):
        entry = self.cli("save", "甩镜", "--en", "Whip Pan", "--alias", "快速甩镜",
                         "--meaning", "镜头快速横摇。", "--example", "从车手甩到终点。")
        self.assertTrue(entry[0]["saved"])
        self.assertEqual(entry[0]["category"], "个人新增")
        for name in ("甩镜", "Whip-Pan", "快速甩镜"):
            self.assertEqual(self.cli("find", name, project="b"), entry)
        self.assertEqual(self.cli("mine"), entry)

    def test_conflicts_preserve_data(self):
        self.cli("save", "土狼时间", "--alias", "踩空补跳")
        original = self.path.read_bytes()
        for args in [("二段跳", "--alias", "踩空补跳"), ("二段跳", "--alias", "Bloom"),
                     ("帧率", "--alias", "FPS"),
                     ("别的词", "--en", "CoyoteTime", "--meaning", "解释", "--example", "示例"),
                     ("土狼时间", "--meaning", "覆盖原义"), ("新词",), ("泛光", "--alias", " ")]:
            self.cli("save", *args, fail=True)
            self.assertEqual(self.path.read_bytes(), original)
        lock = self.folder / "game-terms.lock"
        lock.touch()
        self.cli("save", "二段跳", fail=True)
        self.assertTrue(lock.exists())
        self.assertEqual(self.path.read_bytes(), original)

    def test_corrupt_data(self):
        self.folder.mkdir()
        for content in (b"{", b"{}", b"[42]", b'[{"zh": "x","zh": "y"}]', b"\xff"):
            self.path.write_bytes(content)
            self.cli("save", "景深", fail=True)
            self.cli("mine", fail=True)
            results = self.cli("find", "DOF", warning="仅查内置库")
            self.assertEqual(results[0]["zh"], "景深")
            self.assertEqual(self.path.read_bytes(), content)


if __name__ == "__main__":
    unittest.main()
