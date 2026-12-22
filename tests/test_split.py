import json
import shutil
import subprocess

import pytest
from conftest import ROOT

import split_text
from graphemes import graphemes

FAMILY = "\U0001F468\u200d\U0001F469\u200d\U0001F467"


def conformance_cases():
    for line in (ROOT / "tests/data/GraphemeBreakTest.txt").read_text(encoding="utf-8").splitlines():
        body = line.split("#")[0].strip()
        if body:
            yield ["".join(chr(int(h, 16)) for h in part.split() if h != "\u00d7")
                   for part in body.split("\u00f7") if part.strip()]


def test_unicode_conformance():
    cases = list(conformance_cases())
    assert len(cases) > 800
    wrong = [c for c in cases if graphemes("".join(c)) != c]
    assert not wrong, wrong[:3]


@pytest.mark.parametrize("text, count", [
    ("e\u0301", 1), (FAMILY, 1), ("\U0001F1EC\U0001F1E7\U0001F1EB\U0001F1F7", 2),
    ("\U0001F44D\U0001F3FD", 1), ("\r\n", 1), ("", 0)])
def test_clusters(text, count):
    assert len(graphemes(text)) == count


def test_ligatures_longest_first():
    assert split_text.units("office", keep_ligatures=True) == ["o", "ffi", "c", "e"]
    assert split_text.units("office") == list("office")


@pytest.mark.parametrize("word", ["\u0645\u0631\u062d\u0628\u0627", "\u0928\u092e\u0938\u094d\u0924\u0947",
                                  "\u0e2a\u0e27\u0e31\u0e2a\u0e14\u0e35"])
def test_shaped_scripts_stay_whole(word):
    assert split_text.units(word) == [word]


def test_nonbreaking_space_glues():
    assert [w["text"] for w in split_text.words("10\u00a0km from here")] == ["10\u00a0km", "from", "here"]


def test_cjk_punctuation_does_not_start_a_line():
    assert [w["text"] for w in split_text.words("\u6c34\u3067\u3059\u3002")] == [
        "\u6c34", "\u3067", "\u3059\u3002"]


def test_split_rebuilds_text_and_indexes_run_on():
    text = "Fine coffee,\nfizz " + FAMILY
    result = split_text.split(text, keep_ligatures=True)
    rebuilt = "\n".join("".join(w["text"] + (" " if w["space_after"] else "") for w in line)
                        for line in result["lines"])
    assert rebuilt == text
    flat = [u for line in result["lines"] for w in line for u in w["units"]]
    assert [u["index"] for u in flat] == list(range(result["unit_count"]))


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_typescript_splitter_agrees_with_python():
    version = subprocess.run(["node", "-p", "process.versions.node"], capture_output=True, text=True).stdout
    if int(version.split(".")[0]) < 24:
        pytest.skip("needs a Node version that runs TypeScript directly")
    text = "Fine office fizz,\ncaf\u00e9 " + FAMILY + " \u0928\u092e\u0938\u094d\u0924\u0947 10\u00a0km"
    url = (ROOT / "templates/remotion/src/kinetic/split.ts").as_uri()
    code = (f"import {{splitLines}} from '{url}';"
            f"console.log(JSON.stringify(splitLines({json.dumps(text)}, true)))")
    done = subprocess.run(["node", "--input-type=module", "-e", code], capture_output=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    expected = [[{"text": w["text"], "units": [u["text"] for u in w["units"]]} for w in line]
                for line in split_text.split(text, keep_ligatures=True)["lines"]]
    assert json.loads(done.stdout) == expected
