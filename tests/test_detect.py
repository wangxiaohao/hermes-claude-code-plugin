from conftest import _load

detect = _load("detect", "detect.py")


def test_strip_ansi_removes_color_codes():
    raw = "\x1b[31mhello\x1b[0m \x1b[1mworld\x1b[0m"
    assert detect.strip_ansi(raw) == "hello world"


def test_is_busy_true_when_marker_present():
    pane = "doing work...\n  (esc to interrupt)\n"
    assert detect.is_busy(pane) is True


def test_is_busy_false_when_idle():
    pane = "> \n  ? for shortcuts\n"
    assert detect.is_busy(pane) is False


def test_is_busy_ignores_ansi():
    pane = "\x1b[2m(esc to interrupt)\x1b[0m"
    assert detect.is_busy(pane) is True


def test_last_nonempty_lines():
    text = "a\n\nb\n  \nc\n\n\n"
    assert detect.last_nonempty_lines(text, 2) == ["b", "c"]


def test_looks_like_question_true():
    assert detect.looks_like_question("Which file should I modify?") is True


def test_looks_like_question_false():
    assert detect.looks_like_question("Done. Updated 3 files.") is False
