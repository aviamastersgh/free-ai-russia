import json, re, sys, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import update as u  # noqa: E402


def model(i, price="0", out=("text",)):
    return {"id": i, "name": "N | <b>x</b> (free)", "context_length": 262144, "pricing": {"prompt": price, "completion": price}, "architecture": {"input_modalities": ["image", "text"], "output_modalities": list(out)}}


class Update(unittest.TestCase):
    def test_only_real_free_text_models(self):
        got = u.free_models({"data": [model("a/b:free"), model("~a/latest:free"), model("a/paid:free", "0.1"), model("a/c"), model("a/song:free", out=("audio",))]})
        self.assertEqual([m["id"] for m in got], ["a/b:free"])
        self.assertNotRegex(got[0]["name"], r"[|<>]")

    def test_broken_source_keeps_data(self):
        saved = []
        with mock.patch.object(u, "get", side_effect=ValueError("bad")), mock.patch.object(u, "alive", return_value=None), mock.patch.object(u, "save", lambda n, v: saved.append(n)):
            u.refresh()
        self.assertEqual(saved, ["status.json"])

    def test_readme_is_current_and_links_are_labelled(self):
        t = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(u.build(t), t)
        for f in [ROOT / "README.md", *ROOT.glob("docs/*.md")]:
            s = f.read_text(encoding="utf-8")
            if "/go/" in s:   # the page that carries the link must say that it is a partner link
                self.assertRegex(s, r"(?i)ссылка на VPN партнёрская", f.name)
            for m in re.finditer(r"\]\((?!https?://|#|mailto:)([^)#]+)", s):
                self.assertTrue((f.parent / m[1]).exists(), f"{f.name}: {m[1]}")

    def test_every_status_has_a_source(self):
        for s in json.loads((ROOT / "data" / "services.json").read_text(encoding="utf-8"))["services"]:
            self.assertTrue(s["source"].startswith("https://") and s["ru"] in u.RU, s["name"])
            self.assertEqual(s["ru"] == "no", s["kind"] == "closed")


if __name__ == "__main__":
    unittest.main()
