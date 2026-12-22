import json
import shutil
import subprocess
import sys
from fractions import Fraction

import pytest
from conftest import ROOT

import caption_frames as cf
import make_preview

WORDS = json.loads((ROOT / "examples/advanced/words.json").read_text(encoding="utf-8"))


def plan(**changes):
    return cf.build(cf.load_words(json.loads(json.dumps(WORDS))), cf.Options(**changes))


def test_accepted_input_shapes_agree():
    plain = [{"word": "Hi", "start": 0.5, "end": 0.9}]
    for shape in (plain, {"words": plain}, {"segments": [{"words": plain}]},
                  [{"text": " Hi", "startMs": 500, "endMs": 900}]):
        assert cf.load_words(shape) == [{"text": "Hi", "start": 0.5, "end": 0.9}]


def test_bad_input():
    with pytest.raises(ValueError):
        cf.load_words([{"word": "a", "start": 2, "end": 1}])
    with pytest.raises(ValueError):
        cf.load_words([{"word": "a", "start": 1, "end": 2}, {"word": "b", "start": 0, "end": 1}])


def test_fractional_rate_is_exact():
    rate = Fraction(30000, 1001)
    assert cf.frame_at(1001.0, rate) == 30000


def test_pages_break_on_sentence_and_do_not_overlap():
    result = plan(tail=0.2)
    assert [p["text"] for p in result["pages"]] == ["Twelve hours, cold water.", "Nothing rushed."]
    first, second = result["pages"]
    assert second["startFrame"] - first["endFrame"] == 2
    for page in result["pages"]:
        for word in page["words"]:
            assert page["startFrame"] <= word["startFrame"] < word["endFrame"] <= page["endFrame"]
    assert result["durationInFrames"] == 150
    assert not result["warnings"]


def test_word_limit_and_lead():
    result = plan(max_words=2, lead=0)
    assert all(len(p["words"]) <= 2 for p in result["pages"])
    assert result["pages"][0]["startFrame"] == 75


def test_beat_snap_only_inside_window():
    words = [{"text": "go", "start": 1.0, "end": 1.4}]
    assert cf.build([dict(words[0])], cf.Options(lead=0), [1.05])["pages"][0]["startFrame"] == 32
    assert cf.build([dict(words[0])], cf.Options(lead=0), [1.2])["pages"][0]["startFrame"] == 30


def test_two_words_on_one_beat_are_never_active_together():
    words = [{"text": "go", "start": 1.0, "end": 1.02}, {"text": "now", "start": 1.02, "end": 1.4}]
    first, second = cf.build(words, cf.Options(lead=0), [1.0])["pages"][0]["words"]
    assert first["endFrame"] <= second["startFrame"] < second["endFrame"]


def test_fast_speech_warns_and_strict_fails(tmp_path):
    fast = [{"word": "extraordinarily", "start": 0, "end": 0.2},
            {"word": "complicated.", "start": 0.2, "end": 0.4},
            {"word": "Next.", "start": 0.5, "end": 0.7}]
    source = tmp_path / "w.json"
    source.write_text(json.dumps(fast), encoding="utf-8")
    assert cf.main([str(source), "--strict", "--out", str(tmp_path / "p.json")]) == 1


def test_presets_are_complete():
    presets = json.loads((ROOT / "templates/remotion/src/kinetic/presets.json").read_text(encoding="utf-8"))
    for preset in presets["entrances"].values():
        assert preset["split"] in ("line", "word", "grapheme")
        assert set(preset["from"]) <= {"opacity", "y", "scale", "blur"}
        assert preset["stagger"] >= 0 and preset["seconds"] > 0
    assert presets["exit"]["seconds"] < min(
        p["seconds"] for n, p in presets["entrances"].items() if n != "type")


@pytest.mark.parametrize("script", ["build_grapheme_tables", "graphemes", "split_text",
                                    "reading_time", "caption_frames", "make_preview"])
def test_help(script):
    done = subprocess.run([sys.executable, str(ROOT / "scripts" / f"{script}.py"), "--help"],
                          capture_output=True)
    assert done.returncode == 0, done.stderr


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg not installed")
def test_preview_gif_and_sheet(tmp_path):
    clip = tmp_path / "c.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=320x180:rate=30:duration=1",
                    str(clip)], check=True)
    assert make_preview.main([str(clip), "--gif", str(tmp_path / "c.gif"), "--width", "160"]) == 0
    assert make_preview.main([str(clip), "--sheet", str(tmp_path / "s.png"), "--at", "0.1", "0.5",
                              "--columns", "2", "--width", "160"]) == 0
    assert (tmp_path / "c.gif").stat().st_size > 0 and (tmp_path / "s.png").stat().st_size > 0
