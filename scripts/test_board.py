"""Run with python -B scripts/test_board.py. Tests write only to temporary directories."""
import json
import tempfile
import unittest
from pathlib import Path

from board import compile_board, export, unique_pairs

ASSETS = Path(__file__).resolve().parent.parent / "assets"
SOURCE = (ASSETS / "source.txt").read_text(encoding="utf-8")


def demo():
    return json.loads((ASSETS / "demo.json").read_text(encoding="utf-8"))


def dialogue():
    return dict(title="补票", style="二维动态漫，室内窗光。", limit=8, total=5,
                voices={"小满":"中音，收字轻","站长":"低音，尾字短"},
                lines=[dict(id="a", who="小满", kind="现场", text="我还要补一张票。"),
                       dict(id="b", who="站长", kind="现场", text="回去的？")],
                beats={"A":"站长停下数钱的手"},
                segments=[dict(id="01", image="柜台俯视，小满在左，站长在右。", context="柜台前，小满在左，站长在右。",
                               shots=[dict(id="1", end=1, camera="中景。", action="小满向柜台里问。"),
                                      dict(id="2", end=5, camera="切柜台内。", action="站长听完才抬头，数钱的手停了。", beats=["A"])],
                               audio=[dict(line="a", start=0, end=2),dict(line="b", start=3, end=4)])])


class TestBoard(unittest.TestCase):
    def test_demo(self):
        result = compile_board(demo(), SOURCE)
        self.assertEqual([r["end"] for r in result["rows"]], [2.9,4.5,9.5,12.6,14])
        self.assertIn("4.5–5.5秒", result["rows"][2]["focus"])
        self.assertIn("0–1秒", result["segments"][1]["video"])
        self.assertIn("10–12.45秒", result["rows"][3]["focus"])
        self.assertIn("0.5–2.95秒", result["segments"][2]["video"])

    def test_dialogue_over_cut(self):
        result = compile_board(dialogue(), "小满说“我还要补一张票。”站长停下数钱的手，问“回去的？”")
        self.assertEqual(result["markdown"].count("我还要补一张票。"), 1)
        self.assertIn("小满原声延续至2秒", result["rows"][1]["focus"])

    def test_speech_belongs_to_its_beat(self):
        q = dialogue()
        q["segments"][0]["shots"][1]["action"] = [
            dict(end=2, text="站长听着。"), dict(end=3, text="站长停下数钱的手。"),
            dict(end=4, text="站长问。"), dict(end=5, text="站长等回答。")]
        result = compile_board(q)
        for text in [result["segments"][0]["video"], result["rows"][1]["focus"]]:
            self.assertEqual(text.count("回去的？"), 1)
            self.assertEqual(text.count("原声延续"), 1)
            self.assertLess(text.index("站长问。"), text.index("回去的？"))
            self.assertLess(text.index("回去的？"), text.index("站长等回答。"))

    def test_repeated_line(self):
        q = dialogue()
        q["lines"][0]["text"] = "回去的？"
        self.assertEqual(compile_board(q)["markdown"].count("回去的？"), 2)

    def test_split_line_across_inputs(self):
        q = dialogue()
        first = q["segments"][0]
        second = dict(id="02", image="台内，站长低头数钱。", context=first["context"],
                      shots=[first["shots"].pop()], audio=[dict(line="a", start=0, end=1, part="一张票。"),first["audio"].pop()])
        second["shots"][0]["end"] = 4
        first["audio"][0].update(part="我还要补", end=1)
        q["segments"].append(second)
        self.assertEqual(len(compile_board(q)["segments"]), 2)
        second["audio"][0]["part"] = "一张票"
        with self.assertRaisesRegex(ValueError, "还原不符"):
            compile_board(q)

    def test_parallel_speech(self):
        q = dialogue()
        q["segments"][0]["audio"][1].update(start=1.5, end=2.5, mix=True)
        self.assertEqual(compile_board(q)["total"], 5)
        q["lines"][1]["who"] = "小满"
        with self.assertRaisesRegex(ValueError, "相撞"):
            compile_board(q)

    def test_numeral_and_recording(self):
        q = dialogue()
        q["lines"][0]["text"] = "还差120元。"
        with self.assertRaisesRegex(ValueError, "units"):
            compile_board(q)
        q["segments"][0]["audio"][0].update(units=7)
        self.assertIn("7/8", compile_board(q)["check"])
        q["segments"][0]["audio"][0] = dict(line="a", start=0, end=2, recorded=1.9)
        self.assertIn("录音时长 1.9", compile_board(q)["check"])

    def test_no_speech(self):
        q = demo()
        q.update(segments=[q["segments"][1]], lines=[], beats={k:v for k,v in q["beats"].items() if k in ("E4","E5","E6","E7","E8")})
        result = compile_board(q)
        self.assertEqual(result["total"], 5)
        self.assertNotIn("【声线】", result["segments"][0]["video"])

    def test_source(self):
        with self.assertRaisesRegex(ValueError, "第 1 句"):
            compile_board(demo(),SOURCE.replace("开门","推门"))
        with self.assertRaisesRegex(ValueError, "引语"):
            compile_board(demo(),SOURCE+"“等一下。”")
        with self.assertRaisesRegex(ValueError, "事件原文"):
            compile_board(demo(),SOURCE.replace("半步","两步"))

    def test_safe_files_and_no_overwrite(self):
        q = demo()
        q["segments"][0]["context"] += "</script><b>&"
        result = compile_board(q, SOURCE)
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            export(result, out)
            self.assertNotIn("</script><b>", (out/"预览.html").read_text(encoding="utf-8"))
            self.assertEqual((out/"双字段.txt").read_text(encoding="utf-8").count("_::~FIELD::~_"), 3)
            self.assertEqual((out/"时间总览.md").read_text(encoding="utf-8"), result["markdown"])
            with self.assertRaisesRegex(ValueError, "已存在"):
                export(result, out)

    def test_duplicate_json(self):
        with self.assertRaisesRegex(ValueError, "键重复"):
            json.loads('{"a":1,"a":2}', object_pairs_hook=unique_pairs)

    def test_preview_only(self):
        q = demo()
        q.pop("voices")
        q.pop("style")
        q["segments"][0].pop("image")
        q["segments"][1].pop("context")
        q["segments"][2]["context"] = "不对外展示的内部备注"
        data = compile_board(q, SOURCE, preview_only=True)
        self.assertIn("3 段", data["markdown"])
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            export(data, out)
            self.assertEqual(len(list(out.iterdir())), 2)
            self.assertNotIn("不对外展示的内部备注", (out/"预览.html").read_text(encoding="utf-8"))


def negative(mutate, message):
    def test(self):
        q = demo()
        mutate(q, q["segments"][0]["audio"], q["segments"][1]["shots"][0])
        with self.assertRaisesRegex(ValueError, message):
            compile_board(q, SOURCE)
    return test


for name, mutation, message in [
    ("short_window", lambda q,a,s:a[0].update(end=2.79), "超量"),
    ("lost_line", lambda q,a,s:a.pop(), "台词漏用"),
    ("repeated_line_id", lambda q,a,s:a[1].update(line="D1", recorded=0.5), "台词漏用"),
    ("lost_beat", lambda q,a,s:s["beats"].pop(), "事件首次覆盖"),
    ("wrong_beat_order", lambda q,a,s:s["beats"].reverse(), "事件首次覆盖"),
    ("impossible_state", lambda q,a,s:s["set"].update(光幕="完好"), "状态不接"),
    ("overlap", lambda q,a,s:a[1].update(start=2), "相撞"),
    ("overrun", lambda q,a,s:a[1].update(end=4.51), "发声窗"),
    ("lost_voice", lambda q,a,s:q["voices"].pop("门外声"), "缺声线"),
    ("recorded_too_long", lambda q,a,s:a[1].update(recorded=0.51), "录音超过"),
    ("duration", lambda q,a,s:q.update(limit=4.9), "超过 limit"),
    ("platform", lambda q,a,s:q.update(platform_limit=4.95), "超过 platform_limit"),
    ("fixed", lambda q,a,s:q.update(fixed_segment=8), "固定段长"),
    ("total", lambda q,a,s:q.update(total=13), "总长应为"),
    ("max_total", lambda q,a,s:q.update(max_total=13.99), "整片上限"),
    ("chars", lambda q,a,s:q.update(max_chars=400), "视频正文超字符"),
    ("duplicate_id", lambda q,a,s:s.update(id="001"), "镜号 编号重复"),
    ("phase_overrun", lambda q,a,s:s["action"][1].update(end=5.2), "节拍倒序或越界"),
    ("phase_gap", lambda q,a,s:s["action"].pop(), "未覆盖至镜尾"),
    ("cut_order", lambda q,a,s:q["segments"][0]["shots"][0].update(end=4.6), "累计镜尾"),
]:
    setattr(TestBoard, "test_"+name, negative(mutation, message))


if __name__ == "__main__":
    unittest.main(verbosity=2)
