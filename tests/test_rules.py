import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from overdraw.drawing import geometry
from overdraw.drawing.history import History
from overdraw.drawing.tools import ToolBox, tool_for_key
from overdraw.interface.hotkey import parse_hotkey
from overdraw.reading.text_cleanup import fix_digits, join_lines
from overdraw.timer.clock import COUNTDOWN, STOPWATCH, Clock, format_seconds
from overdraw.updates.release import INSTALLER_NAME, is_newer, parse_release


class GeometryTest(unittest.TestCase):
    def test_shift_keeps_square(self):
        self.assertEqual(geometry.shape_points("rect", (0, 0), (10, -4), proportional=True), [0, 0, 10, -10])

    def test_shift_straightens_line(self):
        self.assertEqual(geometry.shape_points("line", (0, 0), (10, 3), proportional=True), [0, 0, 10, 0])

    def test_alt_draws_from_center(self):
        self.assertEqual(geometry.shape_points("ellipse", (5, 5), (8, 9), from_center=True), [2, 1, 8, 9])

    def test_rotates_around_center(self):
        for value, expected in zip(geometry.rotate([1, 0], (0, 0), 90), [0, 1]):
            self.assertAlmostEqual(value, expected)

    def test_stretches_only_the_pulled_side(self):
        self.assertEqual(geometry.stretch([0, 0, 10, 10], "e", 10, 99), [0, 0, 20, 10])


class HistoryTest(unittest.TestCase):
    def test_undo_and_redo(self):
        history = History()
        history.record(["a"])
        history.record(["a", "b"])
        self.assertEqual(history.undo(), ["a"])
        self.assertEqual(history.redo(), ["a", "b"])
        self.assertIsNone(history.redo())

    def test_new_change_discards_redo(self):
        history = History()
        history.record(["a"])
        history.undo()
        history.record(["b"])
        self.assertIsNone(history.redo())
        self.assertEqual(history.undo(), [])
        self.assertIsNone(history.undo())


class ToolBoxTest(unittest.TestCase):
    def test_each_tool_keeps_its_size(self):
        tools = ToolBox()
        tools.change_size(3)
        tools.choose("text")
        self.assertEqual(tools.size, 24)
        tools.choose("pen")
        self.assertEqual(tools.size, 7)

    def test_size_stays_in_range(self):
        tools = ToolBox()
        tools.change_size(-100)
        self.assertEqual(tools.size, 1)

    def test_picker_remembers_previous_tool(self):
        tools = ToolBox()
        tools.choose("arrow")
        tools.choose("picker")
        tools.choose("picker")
        self.assertEqual(tools.before_picker, "arrow")

    def test_keys(self):
        self.assertEqual([tool_for_key(key) for key in ("r", "2", "x", "q")], ["rect", "rect", "pen", None])


class ClockTest(unittest.TestCase):
    def setUp(self):
        patch = mock.patch("overdraw.timer.clock.time.monotonic", side_effect=lambda: self.now)
        self.now = 100.0
        patch.start()
        self.addCleanup(patch.stop)

    def test_pause_stops_counting(self):
        clock = Clock()
        clock.start(STOPWATCH)
        self.now += 65
        clock.toggle()
        self.now += 60
        self.assertEqual(clock.seconds, 65)

    def test_countdown_finishes_once(self):
        clock = Clock()
        clock.start(COUNTDOWN, 60)
        self.now += 61
        self.assertTrue(clock.finish_if_due())
        self.assertFalse(clock.finish_if_due())
        self.assertEqual(clock.seconds, 0)

    def test_more_time_resumes_countdown(self):
        clock = Clock()
        clock.start(COUNTDOWN, 60)
        self.now += 61
        clock.finish_if_due()
        clock.adjust(60)
        self.assertTrue(clock.is_running)
        self.assertEqual(clock.seconds, 60)

    def test_format(self):
        self.assertEqual([format_seconds(65), format_seconds(3661)], ["01:05", "1:01:01"])


class ReadingTest(unittest.TestCase):
    def test_fixes_numbers(self):
        for read, expected in (("a 1.3.o.", "a 1.3.0."), ("às 14h3ô", "às 14h30"), ("2e/1e/2e26", "20/10/2026"),
                               ("R$ 1.o5o,oo", "R$ 1.050,00"), ("rodar 0 Overdraw", "rodar o Overdraw")):
            self.assertEqual(fix_digits(read), expected)

    def test_leaves_the_rest_alone(self):
        for text in ("há 0 erros", "0 km", "1o lugar", "1e5", "1.5e3", "main.o", "ele leu", "x = 0 if a else b",
                     "leia 1.3. e depois"):
            self.assertEqual(fix_digits(text), text)

    def test_joins_sentence_cut_by_width(self):
        lines = [("não existe versão mais nova que", 0, 300, 30), ("a 1.3.0.", 0, 60, 10)]
        self.assertEqual(join_lines(lines), "não existe versão mais nova que a 1.3.0.")

    def test_keeps_items_and_code_apart(self):
        items = [("• primeiro item bem comprido aqui", 0, 300, 5), ("• segundo", 0, 80, 5)]
        code = [("total = a + b + c", 0, 300, 40), ("return total", 0, 120, 50)]
        self.assertEqual(join_lines(items).count("\n"), 1)
        self.assertEqual(join_lines(code).count("\n"), 1)


class ReleaseTest(unittest.TestCase):
    def report(self, **changes):
        asset = {"name": INSTALLER_NAME, "digest": "sha256:AB", "browser_download_url": "https://github.com/x"}
        return {"tag_name": "v1.4.0", "html_url": "pagina", "assets": [dict(asset, **changes)]}

    def test_reads_release(self):
        release = parse_release(self.report())
        self.assertEqual((release.version, release.sha256), ("1.4.0", "ab"))

    def test_ignores_what_cannot_be_trusted(self):
        self.assertIsNone(parse_release(self.report(digest=None)))
        self.assertIsNone(parse_release(self.report(browser_download_url="https://github.com.golpe.com/x")))
        self.assertIsNone(parse_release(dict(self.report(), assets=[])))

    def test_compares_numbers(self):
        self.assertTrue(is_newer("1.10.0", "1.9.0"))
        self.assertFalse(is_newer("1.3.0", "1.3.0"))


class HotkeyTest(unittest.TestCase):
    def test_parses(self):
        self.assertEqual(parse_hotkey("F8"), (0x4000, 0x77))
        self.assertEqual(parse_hotkey("ctrl+shift+d"), (0x4006, ord("D")))
        with self.assertRaises(ValueError):
            parse_hotkey("ctrl+")


if __name__ == "__main__":
    unittest.main()
