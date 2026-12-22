import json
from fractions import Fraction

import pytest
from conftest import ROOT

import reading_time as rt


@pytest.mark.parametrize("words, seconds", [(1, 2.2), (5, 3.0), (9, 3.8), (10, 5.0), (20, 7.0), (30, 9.0)])
def test_bcap_appendix_table(words, seconds):
    assert rt.hold_seconds("word " * words, "bcap") == pytest.approx(seconds)


def test_bcap_long_lines_and_significant():
    assert rt.hold_seconds("word " * 20, "bcap", full_lines=3) == pytest.approx(8.0)
    assert rt.hold_seconds("word " * 5, "bcap", significant=True) == pytest.approx(5.0)


@pytest.mark.parametrize("text, words", [
    ("\u00a39.99", 3), ("1,255", 3), ("2,000", 1), ("9:30", 2), ("ages 25-34", 5),
    ("0800 123", 7), ("example.com/offer", 1), ("\u00a314.00", 1), ("25% off", 3), ("APR 4.9%", 3), ("www.example.com today", 2),
    ("twelve-month plan", 3), ("", 0)])
def test_word_counting(text, words):
    assert rt.count_words(text) == words


def test_exclude_brand():
    assert rt.count_words("Tidewell cold brew", ["Tidewell"]) == 2


def test_other_rules():
    assert rt.hold_seconds("x" * 40, "subtitle") == 2.0
    assert rt.hold_seconds("Hi", "subtitle", fps=25) == pytest.approx(0.8)
    assert rt.hold_seconds("one two three four", "bbc") == pytest.approx(1.2)
    assert rt.hold_seconds("one two three four", "ad") == pytest.approx(1.8)


def test_frames_and_size():
    assert rt.to_frames(3.2, 25) == 80
    assert rt.to_frames(1.0, float(Fraction(30000, 1001))) == 30
    assert rt.min_font_size(1080, 0.546875) == 55


def test_simultaneous_text_is_counted_together():
    alone = {"supers": [{"text": "one two three", "in": 0, "out": 2}]}
    both = {"supers": alone["supers"] + [{"text": "four five six seven", "in": 0, "out": 2}]}
    assert rt.check_schedule(alone)[0]["ok"]
    assert not any(r["ok"] for r in rt.check_schedule(both))


def test_short_super_is_not_hidden_by_a_long_one():
    data = {"rule": "ad", "supers": [
        {"id": "legal", "text": "Terms apply", "in": 0, "out": 10},
        {"id": "flash", "text": "Half price", "in": 4, "out": 4.5}]}
    results = {r["id"]: r for r in rt.check_schedule(data)}
    assert results["legal"]["ok"] and not results["flash"]["ok"]
    assert results["flash"]["available_s"] == 0.5
    assert results["flash"]["counted_with"] == ["legal"]


def test_unspaced_scripts_need_a_character_rate():
    japanese = "\u6c34\u3067\u3059\u6c34\u3067\u3059\u6c34\u3067"
    for rule in ("ad", "bcap", "bbc", "subtitle"):
        with pytest.raises(ValueError):
            rt.hold_seconds(japanese, rule)
    assert rt.hold_seconds(japanese, "subtitle", cps=4) == 2.0
    assert rt.main(["text", japanese]) == 2


def test_portrait_size_uses_the_short_side():
    assert rt.min_font_size(1920, 0.546875, video_width=1080) == 55


def test_basic_example_matches_its_readme():
    data = json.loads((ROOT / "examples/basic/supers.json").read_text(encoding="utf-8"))
    assert [r["shortfall_s"] for r in rt.check_schedule(data)] == [0.1, 2.2]
    assert rt.main(["check", str(ROOT / "examples/basic/supers.json")]) == 1


def test_advanced_example_passes():
    assert rt.main(["check", str(ROOT / "examples/advanced/supers.json")]) == 0


def test_advanced_schedule_uses_the_real_entrance_length():
    rise = json.loads((ROOT / "templates/remotion/src/kinetic/presets.json").read_text(encoding="utf-8"))["entrances"]["rise"]
    headline = json.loads((ROOT / "examples/advanced/supers.json").read_text(encoding="utf-8"))["supers"][0]
    pieces = len(headline["text"].split())
    assert headline["in_anim"] == pytest.approx(rise["seconds"] + rise["stagger"] * (pieces - 1))


def test_bad_input_exit_code(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"supers": [{"text": "a", "in": 2, "out": 1}]}', encoding="utf-8")
    assert rt.main(["check", str(bad)]) == 2


@pytest.mark.parametrize("path", ["examples/basic/supers.json", "examples/advanced/supers.json"])
def test_examples_follow_the_schema_keys(path):
    schema = json.loads((ROOT / "templates/supers-schedule.schema.json").read_text(encoding="utf-8"))
    data = json.loads((ROOT / path).read_text(encoding="utf-8"))
    assert set(data) <= set(schema["properties"])
    item = schema["properties"]["supers"]["items"]
    for entry in data["supers"]:
        assert set(item["required"]) <= set(entry) <= set(item["properties"])
