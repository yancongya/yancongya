import importlib.util
import unittest
from datetime import date
from pathlib import Path
from xml.etree import ElementTree

SPEC = importlib.util.spec_from_file_location(
    "profile_data", Path(__file__).resolve().parents[1] / "scripts" / "generate-profile-data.py"
)
data = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(data)


class BrandKitTests(unittest.TestCase):
    def test_project_cards(self):
        root = Path(__file__).resolve().parents[1]
        for lang, prefix in [("", ""), (".zh-CN", "zh-CN/")]:
            md = (root / f"README{lang}.md").read_text(encoding="utf8")
            for slug in data.PROJECTS:
                for suffix in ("", "-still"):
                    path = f"assets/{prefix}stats/{slug}{suffix}.svg"
                    self.assertEqual(md.count(path), 1, path)
                    markup = (root / path).read_text(encoding="utf8")
                    svg = ElementTree.fromstring(markup)
                    self.assertEqual(svg.get("viewBox"), "0 0 392 126")
                    self.assertTrue(svg.find('.//*[@id="release"]').text)
                    if slug != "iSparta-next":
                        self.assertEqual("@keyframes" in markup, not suffix, path)

    def test_profile_order_and_variants(self):
        root = Path(__file__).resolve().parents[1]
        for lang, prefix in [("", ""), (".zh-CN", "zh-CN/")]:
            md = (root / f"README{lang}.md").read_text(encoding="utf8")
            parts = ["profile-hero.svg", "contribution-farm.svg", "github-activity-grid.svg",
                     "github-public-activity.svg", "stats/iSparta-next.svg"]
            positions = [md.index(p) for p in parts]
            self.assertEqual(positions, sorted(positions))
            self.assertEqual(md.count("contribution-farm.svg"), 1)
            for suffix in ("", "-still"):
                path = f"assets/{prefix}stats/iSparta-next{suffix}.svg"
                self.assertIn(path, md)
                svg = ElementTree.parse(root / path)
                self.assertEqual(bool(svg.findall(".//{*}animate")), not suffix)
                self.assertNotIn(svg.find('.//*[@id="release"]').text, (None, "—"))

    def test_live_card_data(self):
        today = date(2026, 12, 12)
        daily, recent = data.histogram([], True, today)
        assets = data.render(0, [("iSparta-next", 123, None)], daily, recent, today)
        for suffix in ("", "-still"):
            svg = assets[f"stats/iSparta-next{suffix}.svg"]
            self.assertIn("★ 123", svg)
            self.assertEqual(svg.count('id="release"'), 1)


def event(day, *, public=True, name="TEST/hello", identifier="one"):
    return {"public": public, "id": identifier, "created_at": f"2026-12-{day:02d}T11:00:00Z",
            "type": "PushEvent", "repo": {"name": name}, "payload": {"secret": "DO_NOT_REPORT"}}


class ProfileDataTests(unittest.TestCase):
    def test_project_visibility_zero_and_unknown(self):
        expected = ("skilldo", 0, date(2026, 12, 15))
        repo = {"full_name": "yancongya/skilldo", "private": False, "visibility": "public",
                "stargazers_count": 0, "pushed_at": "2026-12-15T01:00:00Z"}
        self.assertEqual(data.project("skilldo", repo), expected)
        for invalid in (None, {**repo, "private": True}, {**repo, "visibility": "internal"},
                        {**repo, "full_name": "unrelated/skilldo"}):
            self.assertEqual(data.project("skilldo", invalid), ("skilldo", None, None))

    def test_activity_never_publishes_private_event_or_payload(self):
        today = date(2026, 12, 15)
        rows = [event(12), event(12), event(13, public=False, name="PRIVATE/repo")]
        daily, activity = data.histogram(rows, True, today)
        self.assertEqual(dict(daily)[date(2026, 12, 12)], 1)
        self.assertEqual(dict(daily)[date(2026, 12, 13)], 0)
        self.assertEqual(len(daily), 29)
        self.assertEqual(activity, [(date(2026, 12, 12), "Push", "TEST/hello")])
        assets = data.render(0, [("skilldo", None, None)], daily, activity, today)
        for file in assets.values():
            ElementTree.fromstring(file)
            self.assertNotIn("DO_NOT_REPORT", file)
            self.assertNotIn("PRIVATE/repo", file)
        self.assertIn("Updated —", assets["stats/skilldo.svg"])
        self.assertIn("AI Agent Skills", assets["stats/skilldo.svg"])
        self.assertNotIn("QuickLook", data.PROJECTS)
        self.assertIn("peek-pop-cel", assets["github-public-activity.svg"])
        self.assertNotIn("peek-pop-cel", assets["github-public-activity-compact-still.svg"])
        self.assertIn('width="496"', assets["github-public-activity-compact.svg"])

    def test_event_types_use_real_github_actions(self):
        today = date(2026, 12, 15)
        rows = [{**event(12, identifier=str(i)), "type": kind, "payload": payload}
                for i, (kind, payload) in enumerate((
                    ("WatchEvent", {"action": "started"}), ("ForkEvent", {}),
                    ("CreateEvent", {"ref_type": "repository"}),
                    ("CreateEvent", {"ref_type": "branch"}),
                    ("CreateEvent", {"ref_type": "tag"}),
                ))]
        _, recent = data.histogram(rows, True, today)
        self.assertEqual([kind for _, kind, _ in recent],
                         ["Star", "Fork", "Create repo", "Create branch", "Create tag"])
        markup = data.activity_card(recent, compact=True, still=True)
        ElementTree.fromstring(markup)
        for label in ("Star", "Fork", "Create repo", "Create branch", "Create tag"):
            self.assertIn(label, markup)

    def test_activity_limited_history_is_unknown_not_zero(self):
        daily, _ = data.histogram([event(12)], False, date(2026, 12, 15))
        self.assertIsNone(dict(daily)[date(2026, 12, 12)])
        self.assertEqual(dict(daily)[date(2026, 12, 13)], 0)
        root = ElementTree.fromstring(data.activity_grid(daily))
        cells = list(root.iter("{http://www.w3.org/2000/svg}rect"))
        self.assertEqual(len(cells), 29)
        self.assertEqual(cells[-3].get("class"), "unknown")
        self.assertEqual(cells[-2].get("class"), "l0")

    def test_hero_updates_only_public_numeric_fields(self):
        initial = '<text class="num" id="metric-followers" x="30" y="60">5</text>'
        self.assertIn('>12</text>', data.update_hero_metrics(initial, {"followers": 12}))
        self.assertEqual(data.update_hero_metrics(initial, {"followers": "unknown"}), initial)
        with self.assertRaises(ValueError):
            data.update_hero_metrics(initial + initial, {"followers": 12})

    def test_events_endpoint_and_pagination_cap(self):
        requested = []

        def full(path):
            requested.append(path)
            return [{}] * 100

        self.assertEqual(data.events(full), ([{}] * 300, False))
        self.assertEqual(requested, [f"/users/yancongya/events/public?per_page=100&page={i}" for i in range(1, 4)])
        self.assertEqual(data.events(lambda _: []), ([], True))


if __name__ == "__main__":
    unittest.main()
