import json
from runpy import run_path
import unittest

from test_game_terms import SKILLS, SCRIPT, TermCommands


class ModelingTerms(TermCommands):
    script = SKILLS / "modeling-terms/scripts/terms.py"

    def test_book(self):
        root = self.script.parents[1]
        tool = run_path(str(SCRIPT))
        pages = tool["topics"](root)
        rows = tool["library"](root)
        lookup = tool["read_lookup"](pages, root)
        self.assertEqual(set(pages.values()), {p.name for p in (root / "references/topics").glob("*.md")})
        self.assertEqual(lookup, [{k: row[k] for k in ("zh", "en", "aliases", "category")} for row in rows])
        self.assertEqual(tool["details"](lookup, pages, root), rows)
        self.assertGreaterEqual(len(pages), 12)
        self.assertGreaterEqual(len(rows), 104)
        self.assertTrue(all(row["meaning"] != row["example"] for row in rows))
        print(f'{len(pages)} topics, {len(rows)} terms, {len(tool["index"](rows))} distinct keys')

    def test_disclosure(self):
        labels, reads = self.observed("topics")
        self.assertIn("硬表面与道具", labels)
        self.assertEqual(reads, ["terms.md"])
        meta = ["terms.md", "lookup.tsv"]
        pairs, reads = self.observed("browse", "硬表面与道具")
        self.assertIn({"zh": "倒角", "en": "Bevel"}, pairs)
        self.assertTrue(all(set(p) == {"zh", "en"} for p in pairs))
        self.assertEqual(reads, meta)
        matches, reads = self.observed("find", "边角太尖想让它圆一点", "--names-only")
        self.assertEqual(matches[0], {"zh": "倒角", "en": "Bevel", "category": "硬表面与道具"})
        self.assertEqual(reads, meta)
        for phrase, term, topic in [
            ("Bevel", "倒角", "hard-surface"),
            ("弯胳膊时手肘瘪了", "关节塌陷", "rig"),
            ("头发像面条", "发束", "character"),
            ("贴图被拉长", "UV 拉伸", "uv"),
            ("一圈边", "循环边", "topology"),
            ("面朝里", "面法线", "normals"),
            ("ＯＲＭ", "通道打包", "baking"),
            ("发丝亮带", "各向异性高光", "toon"),
            ("门转起来会跑", "枢轴点", "delivery"),
            ("转一圈看", "转台展示", "forms"),
            ("两张面打架", "深度冲突", "environment"),
            ("SubD", "细分曲面", "sculpt"),
        ]:
            with self.subTest(phrase=phrase):
                rows, reads = self.observed("find", phrase, "--limit", "1")
                self.assertEqual([r["zh"] for r in rows], [term])
                self.assertTrue(rows[0]["example"])
                self.assertEqual(reads, meta + [f"topics/{topic}.md"])
        self.assertEqual(self.observed("find", "x973qpzl"), ([], meta))
        self.assertFalse(self.folder.exists())

    def test_two_entries_one_collection(self):
        game = self.cli("save", "土狼时间", "--alias", "踩空补跳", script=SCRIPT)
        game_path = self.folder / "game-terms.json"
        game_data = game_path.read_bytes()
        saved = self.cli("save", "倒角", "--alias", "磨边", project="modeler")
        self.assertEqual(self.cli("find", "磨边", project="dev"), saved)
        self.assertEqual(self.cli("save", "BEVEL", "--alias", "磨边", project="dev"), saved)
        more = self.cli("save", "形态键", "--alias", "表情滑块", project="dev")
        self.assertEqual(self.cli("find", "表情滑块", project="modeler"), more)
        self.assertEqual(self.cli("mine", "--category", "绑定与形变"), more)
        entries, reads = self.observed("mine", "--names-only")
        self.assertEqual({r["zh"] for r in entries}, {"倒角", "形态键"})
        self.assertEqual(reads, ["terms.md", "lookup.tsv"])
        self.assertEqual(self.cli("mine", script=SCRIPT), game)
        self.assertEqual(game_path.read_bytes(), game_data)
        self.assertEqual(len(json.loads(self.path.read_text(encoding="utf-8"))), 2)
        other = self.root / "other"
        other.mkdir()
        self.assertEqual(self.cli("mine", user=other), [])

    def test_descriptions(self):
        for phrase, term in [("手肘弯起来的时候瘪进去了", "关节塌陷"),
                             ("手肘弯起来瘪进去了", "关节塌陷"),
                             ("模型面数太多想变少一点", "减面"),
                             ("面数想变少", "减面"),
                             ("模型想把面数降下来", "减面"),
                             ("减少多边形数量", "减面"),
                             ("低面数模型", "低模")]:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.cli("find", phrase, "--limit", "1")[0]["zh"], term)
        self.assertEqual(self.cli("find", "跑出平台边缘以后晚一点再按跳还能起跳"), [])

    def test_ambiguous_terms_stay_distinct(self):
        for phrase, game, model in [("TD", "塔防", "纹素密度"), ("低模", "低多边形风格", "低模"),
                                    ("UV展开", "贴图坐标", "UV 展开")]:
            with self.subTest(phrase=phrase):
                self.assertEqual(self.cli("find", phrase, "--names-only", script=SCRIPT)[0]["zh"], game)
                self.assertEqual(self.cli("find", phrase, "--names-only")[0]["zh"], model)
        self.assertFalse(self.folder.exists())

    def test_classified_personal_term(self):
        label = "拓扑与布线"
        args = ["save", "桥接循环边", "--en", "Bridge Edge Loops", "--alias", "连两圈",
                "--category", label, "--meaning", "连接两圈边。", "--example", "把袖口内外圈接起来。"]
        new = self.cli(*args)
        self.assertTrue(new[0]["saved"])
        self.assertEqual(new[0]["category"], label)
        self.assertIn({"zh": "桥接循环边", "en": "Bridge Edge Loops"}, self.cli("browse", label))
        results, reads = self.observed("find", "连两圈", "--category", label)
        self.assertEqual(reads, ["terms.md", "lookup.tsv"])
        self.assertEqual(results, new)
        self.assertEqual(self.cli("mine", "--category", label), new)
        self.assertEqual(self.cli("mine", "--category", "造型与比例"), [])
        self.assertEqual(self.cli("save", "连两圈"), new)
        original = self.path.read_bytes()
        self.cli("save", "连两圈", "--category", "造型与比例", fail=True)
        self.cli("save", "倒角", "--alias", "连两圈", fail=True)
        self.cli("save", "倒角", "--category", "../", fail=True)
        self.assertEqual(self.path.read_bytes(), original)

    def test_conflict_and_corruption(self):
        self.cli("save", "倒角", "--alias", "磨边")
        original = self.path.read_bytes()
        lock = self.path.with_suffix(".lock")
        lock.touch()
        self.cli("save", "发束", fail=True)
        self.assertTrue(lock.exists())
        self.assertEqual(self.path.read_bytes(), original)
        self.cli("save", "土狼时间", script=SCRIPT)
        lock.unlink()
        self.path.write_bytes(b"{")
        self.cli("save", "倒角", fail=True)
        self.cli("mine", fail=True)
        rows = self.cli("find", "倒角", warning="仅查内置库")
        self.assertFalse(rows[0]["saved"])
        self.assertEqual(self.path.read_bytes(), b"{")


if __name__ == "__main__":
    unittest.main()
