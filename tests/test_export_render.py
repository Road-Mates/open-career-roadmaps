"""The export stays read-only and deterministic; the render keeps community content."""

import base64
import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import export  # noqa: E402
import render  # noqa: E402
import roadlib  # noqa: E402


def jwt(role):
    enc = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).decode().rstrip("=")  # noqa: E731
    return f"{enc({'alg': 'HS256'})}.{enc({'role': role, 'iss': 'supabase'})}.sig"


class Keys(unittest.TestCase):
    def test_accepts_only_public_keys(self):
        export.assert_public_key(jwt("anon"))
        export.assert_public_key("sb_publishable_abc")

    def test_refuses_keys_that_could_write(self):
        for key in [jwt("service_role"), jwt("authenticated"), "sb_secret_abc", "not-a-key"]:
            with self.assertRaises(export.ExportError, msg=key):
                export.assert_public_key(key)


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class ReaderIsGetOnlyAndPaginates(unittest.TestCase):
    def test_pages_until_a_short_page(self):
        seen = []

        def urlopen(req, timeout):
            seen.append(req)
            offset = int(req.full_url.split("offset=")[1].split("&")[0])
            rows = [{"i": i} for i in range(offset, min(offset + export.PAGE, 2500))]
            return FakeResponse(json.dumps(rows).encode())

        with mock.patch.object(export.urllib.request, "urlopen", urlopen):
            rows = export.Reader("https://x.supabase.co", "k").get("t", {"select": "i"})
        self.assertEqual(len(rows), 2500)
        self.assertEqual([r.get_method() for r in seen], ["GET", "GET", "GET"])


class FakeReader:
    def __init__(self, tables):
        self.tables = tables

    def get(self, table, params):
        return self.tables[table]


VALID_BODY = {
    "opening": ["Intro."],
    "sections": [{"key": "what", "heading": "What it is", "blocks": [{"kind": "paragraph", "text": "x", "items": []}]}],
    "phases": [{"name": "Learning", "duration": "3 months", "blocks": [], "done_when": "A repo."}],
    "faq": [{"question": "Q?", "answer": "A."}],
    "sources": [{"title": "S", "publisher": "P", "url": "https://example.com"}],
}


def tables(road_on=True):
    res = lambda i, ph, t, kind, road="t1", url=None, note=None: {  # noqa: E731
        "id": f"r{i}", "goal_template_id": road, "template_phase_id": ph, "title": t, "url": url or f"https://ex.com/{t}",
        "resource_type": kind, "note": note, "created_at": f"2026-01-0{i}"}
    return {
        "feature_flags": [{"key": "road", "enabled": road_on}, {"key": "resources", "enabled": False}],
        "goal_templates": [
            {"id": "t2", "canonical_name": "zoo keeper", "slug": "zoo-keeper", "category": "education"},
            {"id": "t1", "canonical_name": "ai engineer", "slug": "ai-engineer", "category": "tech-data"},
            {"id": "t3", "canonical_name": "empty road", "slug": "empty-road", "category": "tech-data"},
        ],
        "template_phases": [
            {"id": "p2", "template_id": "t1", "name": "shipping LLM apps", "typical_duration": "2 months", "proof_needed": "A live app.",
             "description": "Ship it.", "common_bottlenecks": [{"text": "Scope creep"}, "Evals", {"what": "Cost"}, 3, ""], "order_index": 1},
            {"id": "p1", "template_id": "t1", "name": "learning python", "typical_duration": "3 months", "proof_needed": "A repo.",
             "description": " Learn it. ", "common_bottlenecks": [], "order_index": 0},
            {"id": "p3", "template_id": "t2", "name": "volunteering", "typical_duration": None, "proof_needed": None,
             "description": None, "common_bottlenecks": None, "order_index": 0},
        ],
        "phase_resources": [
            res(5, "p1", "fifth", "tool", note=" Free. "), res(1, "p1", "book", "book"), res(2, "p1", "docs", "doc"),
            res(3, "p1", "course", "course"), res(4, "p1", "video", "video"),
            res(6, "p2", "tool", "tool"), res(7, "p2", "bad link", None, url="javascript:alert(1)"),
            res(8, None, "whole road", "doc"),
        ],
        "road_articles": [{"template_id": "t1", "body": VALID_BODY}, {"template_id": "t2", "body": {"opening": "not a list"}}],
    }


class Build(unittest.TestCase):
    def test_refuses_when_the_road_switch_is_off(self):
        with self.assertRaises(export.ExportError):
            export.build(FakeReader(tables(road_on=False)))

    def test_shape_order_and_resources(self):
        data = export.build(FakeReader(tables()))
        self.assertEqual([r["slug"] for r in data["roads"]], ["ai-engineer", "zoo-keeper"])  # category order; no empty road
        ai = data["roads"][0]
        self.assertEqual([p["name"] for p in ai["phases"]], ["Learning Python", "Shipping LLM Apps"])
        self.assertEqual(ai["summary"], "Two phases, from learning python to shipping LLM apps.")
        self.assertEqual(ai["guide_url"], "https://roadmates.co/roadmaps/ai-engineer/how-to-become")
        self.assertIsNone(data["roads"][1]["guide_url"])
        # Every official resource, untrimmed, per phase, oldest first: books too, five in a phase, no cap.
        p1, p2 = ai["phases"]
        self.assertEqual([r["title"] for r in p1["resources"]], ["book", "docs", "course", "video", "fifth"])
        self.assertEqual(p1["resources"][-1], {"title": "fifth", "url": "https://ex.com/fifth", "type": "tool", "note": "Free."})
        self.assertEqual(p2["resources"][1], {"title": "bad link", "url": None, "type": None, "note": None})  # never an unsafe href
        self.assertEqual(ai["road_resources"], [{"title": "whole road", "url": "https://ex.com/whole road", "type": "doc", "note": None}])
        self.assertEqual((p1["description"], p2["description"]), ("Learn it.", "Ship it."))
        self.assertEqual(p2["sticking_points"], ["Scope creep", "Evals", "Cost"])
        self.assertEqual(data["roads"][1]["phases"][0]["sticking_points"], [])
        self.assertEqual(data["categories"], [{"slug": "tech-data", "label": "Tech & Data", "roads": 1},
                                              {"slug": "education", "label": "Education & Academia", "roads": 1}])

    def test_same_input_same_bytes(self):
        a = json.dumps(export.build(FakeReader(tables())), ensure_ascii=False, indent=2)
        t = tables()
        for k in ("goal_templates", "template_phases", "phase_resources"):
            t[k] = list(reversed(t[k]))
        b = json.dumps(export.build(FakeReader(t)), ensure_ascii=False, indent=2)
        self.assertEqual(a, b)


class ReviewFindings(unittest.TestCase):
    def test_a_road_without_a_stored_slug_is_skipped(self):
        t = tables()
        t["goal_templates"][1]["slug"] = None
        self.assertEqual([r["slug"] for r in export.build(FakeReader(t))["roads"]], ["zoo-keeper"])

    def test_a_guide_the_site_would_hide_is_not_linked(self):
        self.assertTrue(export.guide_is_valid(VALID_BODY))
        for bad in [None, {}, {**VALID_BODY, "sections": [{"key": "nope", "heading": "h", "blocks": []}]},
                    {**VALID_BODY, "sources": [{"title": "t", "publisher": "p", "url": "javascript:alert(1)"}]},
                    {**VALID_BODY, "faq": [{"question": "", "answer": "a"}]}]:
            self.assertFalse(export.guide_is_valid(bad), bad)

    def test_a_phase_name_with_no_latin_letters_links_its_section(self):
        self.assertEqual(export.phase_url("https://roadmates.co/roadmaps/x", "Öğrenme", 2), "https://roadmates.co/roadmaps/x/renme")
        self.assertEqual(export.phase_url("https://roadmates.co/roadmaps/x", "日本語", 3), "https://roadmates.co/roadmaps/x#phase-3")

    def test_an_invalid_export_is_refused_before_writing(self):
        data = export.build(FakeReader(tables()))
        export.validate(data)
        data["roads"][0]["title"] = "x" * 200
        with self.assertRaises(export.ExportError):
            export.validate(data)


class Text(unittest.TestCase):
    def test_articles_for_acronyms(self):
        cases = {"UK Skilled Worker": "a", "US Green Card Holder": "a", "UI/UX Designer": "a", "SEO Specialist": "an",
                 "MMA Fighter": "an", "HVAC Technician": "an", "AI Engineer": "an", "GRE High Scorer": "a",
                 "IELTS-ready English Learner": "an", "University Lecturer": "a", "Engineer": "an", "DJ": "a"}
        for title, article in cases.items():
            self.assertEqual(roadlib.with_article(title), f"{article} {title}")


    def test_display_name(self):
        self.assertEqual(roadlib.display_name("ui/ux designer"), "UI/UX Designer")
        self.assertEqual(roadlib.display_name("ux engineer"), "UX Engineer")
        self.assertEqual(roadlib.display_name("learning SQL and the basics"), "Learning SQL and the Basics")

    def test_markdown_escaping(self):
        self.assertEqual(roadlib.md_text("a | b [c] <d>"), "a \\| b \\[c\\] &lt;d&gt;")

    def test_snippets_link_to_the_canonical_road(self):
        road = export.build(FakeReader(tables()))["roads"][0]
        for snippet in (roadlib.embed_iframe(road), roadlib.embed_card(road), roadlib.attribution_html(road)):
            self.assertIn('href="https://roadmates.co/roadmaps/ai-engineer"', snippet)
            self.assertNotIn("nofollow", snippet)


class Render(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "roads").mkdir()
        (self.tmp / "docs").mkdir()
        (self.tmp / "README.md").write_text("intro\n<!-- BEGIN GENERATED:stats -->\n<!-- END GENERATED:stats -->\n"
                                           "<!-- BEGIN GENERATED:index -->\n<!-- END GENERATED:index -->\noutro\n")
        self.patches = [mock.patch.object(render, "ROADS_DIR", self.tmp / "roads"),
                        mock.patch.object(render, "DOCS", self.tmp / "docs"),
                        mock.patch.object(render, "README", self.tmp / "README.md")]
        for p in self.patches:
            p.start()
        self.data = export.build(FakeReader(tables()))

    def tearDown(self):
        for p in self.patches:
            p.stop()
        shutil.rmtree(self.tmp)

    def write(self, files):
        for path, text in files.items():
            if text is None:
                path.unlink()
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)

    def test_sticking_points_survive_a_re_export(self):
        self.write(render.plan(self.data))
        f = self.tmp / "roads" / "ai-engineer.md"
        text = f.read_text()
        self.assertFalse(render.has_contributions(text))
        text = text.replace("_None yet.", "- **Phase 1, Learning Python:** tutorial hell. Building one ugly app fixed it.\n\n_None yet.", 1)
        f.write_text(text)
        self.assertTrue(render.has_contributions(text))
        self.data["roads"][0]["phases"][0]["duration"] = "4 months"
        self.write(render.plan(self.data))
        after = f.read_text()
        self.assertIn("tutorial hell", after)
        self.assertIn("| 4 months |", after)
        self.assertEqual(render.plan(self.data)[f], after)  # idempotent

    def test_road_file_has_every_phase_and_resource(self):
        files = render.plan(self.data)
        text = files[self.tmp / "roads" / "ai-engineer.md"]
        for needle in ["### 1. Learning Python", "Learn it.", "**Done when:** A repo.", "- [book](https://ex.com/book) (Book)",
                       "- [fifth](https://ex.com/fifth) (Tool): Free.", "- bad link", "**Where people get stuck:**",
                       "- Scope creep", "## Resources for the whole road"]:
            self.assertIn(needle, text)
        self.assertNotIn("javascript:", text)
        self.assertEqual(text.count("](https://ex.com/"), 7)  # 6 linked phase resources + the road's one

    def test_readme_prose_is_kept(self):
        self.write(render.plan(self.data))
        readme = (self.tmp / "README.md").read_text()
        self.assertTrue(readme.startswith("intro\n") and readme.endswith("outro\n"))
        self.assertIn("[AI Engineer](roads/ai-engineer.md)", readme)

    def test_a_retired_road(self):
        self.write(render.plan(self.data))
        gone = self.tmp / "roads" / "zoo-keeper.md"
        self.data["roads"] = self.data["roads"][:1]
        self.data["categories"] = self.data["categories"][:1]
        self.assertIsNone(render.plan(self.data)[gone])  # empty sticking points: deleted
        gone.write_text(gone.read_text().replace("_None yet.", "- **Phase 1, Volunteering:** real content.\n\n_None yet."))
        with self.assertRaises(render.RenderError):  # contributions: never deleted silently
            render.plan(self.data)

    def test_broken_markers_fail_loudly(self):
        self.write(render.plan(self.data))
        f = self.tmp / "roads" / "ai-engineer.md"
        f.write_text(f.read_text().replace("<!-- END GENERATED:road -->", ""))
        with self.assertRaises(render.RenderError):
            render.plan(self.data)

    def test_docs_links_are_followed(self):
        files = render.plan(self.data)
        index = files[self.tmp / "docs" / "index.html"]
        self.assertIn('href="https://roadmates.co/roadmaps/ai-engineer?utm_source=github-pages', index)
        for text in (t for p, t in files.items() if t and p.suffix == ".html"):
            self.assertNotIn("nofollow", text)


    def test_every_page_has_the_social_card(self):
        files = render.plan(self.data)
        pages = [t for p, t in files.items() if t and p.suffix == ".html"]
        self.assertTrue(pages)
        for text in pages:
            self.assertIn('<meta property="og:image" content="https://road-mates.github.io/open-career-roadmaps/'
                          'assets/social-card.png">', text)
            self.assertIn('<meta name="twitter:card" content="summary_large_image">', text)

    def test_badges_group_thousands(self):
        road = self.data["roads"][0]
        data = dict(self.data, roads=[dict(road, phases=road["phases"] * (1200 // len(road["phases"]) + 1))])
        stats = render.readme_blocks(data)["stats"]
        n = len(data["roads"][0]["phases"])
        self.assertIn(f"badge/phases-{n // 1000}%2C{n % 1000:03d}-", stats)
        self.assertIn(f'alt="{n:,} phases"', stats)

if __name__ == "__main__":
    unittest.main()
