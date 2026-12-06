import os
import unittest
import xml.etree.ElementTree as ET

import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.update_profile import (
    generate_stats_svg,
    generate_streak_svg,
    calculate_streaks,
    format_event,
    filter_and_format_events,
    update_readme_content,
    get_local_repo_events,
    parse_existing_private_activity,
)


class TestProfileUpdater(unittest.TestCase):
    def test_calculate_streaks(self):
        # 5 days: Day 1 (1), Day 2 (2), Day 3 (0), Day 4 (3), Day 5 (1)
        days = [
            {"date": "2026-11-26", "contributionCount": 1},
            {"date": "2026-11-27", "contributionCount": 2},
            {"date": "2026-11-28", "contributionCount": 0},
            {"date": "2026-11-29", "contributionCount": 3},
            {"date": "2026-11-30", "contributionCount": 1},
        ]
        total, current, longest, date_range = calculate_streaks(days)
        self.assertEqual(total, 7)
        self.assertEqual(current, 2)
        self.assertEqual(longest, 2)
        self.assertEqual(date_range, "Nov 26, 2026 - Nov 30, 2026")

    def test_generate_stats_svg_valid_xml(self):
        stats = {
            "login": "iLPdev",
            "stars": 20,
            "commits": 52,
            "prs": 3,
            "issues": 0,
            "contributed_to": 4,
        }
        svg_content = generate_stats_svg(stats)
        self.assertIn("<svg", svg_content)
        self.assertIn("</svg>", svg_content)
        self.assertIn("Total Stars", svg_content)
        self.assertIn("20", svg_content)
        self.assertIn("Total Commits", svg_content)
        self.assertIn("52", svg_content)

        root = ET.fromstring(svg_content)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(root.attrib.get("viewBox"), "0 0 450 195")

    def test_generate_streak_svg_valid_xml(self):
        streak_data = {
            "total_contributions": 78,
            "current_streak": 5,
            "longest_streak": 14,
            "date_range": "Jan 1 - Dec 5",
        }
        svg_content = generate_streak_svg(streak_data)
        self.assertIn("<svg", svg_content)
        self.assertIn("</svg>", svg_content)
        self.assertIn("Total Contributions", svg_content)
        self.assertIn("78", svg_content)
        self.assertIn("Current Streak", svg_content)
        self.assertIn("5 days", svg_content)
        self.assertIn("Longest Streak", svg_content)
        self.assertIn("14 days", svg_content)

        root = ET.fromstring(svg_content)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertEqual(root.attrib.get("viewBox"), "0 0 495 195")

    def test_filter_and_format_events_deduplication(self):
        # Two events on same day for same repo: PullRequestEvent should beat PushEvent
        events = [
            {
                "type": "PushEvent",
                "repo": {"name": "iLPdev/prs"},
                "payload": {"ref": "refs/heads/main"},
                "created_at": "2026-11-30T01:30:00Z",
            },
            {
                "type": "PullRequestEvent",
                "repo": {"name": "iLPdev/prs"},
                "payload": {"action": "merged", "pull_request": {"title": "Update tactical GUI", "html_url": "https://github.com/iLPdev/prs/pull/151"}},
                "created_at": "2026-11-30T01:33:00Z",
            },
        ]
        bullets = filter_and_format_events(events, limit=5)
        self.assertEqual(len(bullets), 1)
        self.assertIn("Merged PR", bullets[0])

    def test_update_readme_content(self):
        original_readme = """# Profile

### ⚡ Recent Activity
<!-- RECENT_ACTIVITY:START -->
Old stale content
<!-- RECENT_ACTIVITY:END -->

### Next Section
"""
        new_activity_md = "- 🔨 Pushed to [`iLPdev/prs`](https://github.com/iLPdev/prs) (`main`) — *2026-11-30*"
        updated = update_readme_content(original_readme, new_activity_md)
        self.assertIn(new_activity_md, updated)
        self.assertNotIn("Old stale content", updated)
        self.assertIn("### Next Section", updated)

    def test_format_event_private_repo(self):
        event = {
            "type": "PushEvent",
            "repo": {"name": "iLPdev/nfs", "display_name": "NFS (NukeFire Script)"},
            "payload": {"ref": "refs/heads/main"},
            "created_at": "2026-12-03T10:42:00-08:00",
            "is_private": True,
        }
        bullet = format_event(event)
        self.assertEqual(bullet, "- 🔨 Pushed to **NFS (NukeFire Script)** (`main`) — *2026-12-03*")
        self.assertNotIn("https://github.com/iLPdev/nfs", bullet)

    def test_get_local_repo_events_nonexistent_dir(self):
        events = get_local_repo_events("/nonexistent/directory/that/does/not/exist")
        self.assertEqual(events, [])

    def test_parse_existing_private_activity(self):
        readme_content = """### ⚡ Recent Activity
<!-- RECENT_ACTIVITY:START -->
- 🔨 Pushed to [`iLPdev/iLPdev`](https://github.com/iLPdev/iLPdev) (`master`) — *2026-12-06*
- 🔨 Pushed to **NFS (NukeFire Script)** (`main`) — *2026-12-03*
- 🔀 Reopened PR [`PR #151`](https://github.com/iLPdev/prs) in [`iLPdev/prs`](https://github.com/iLPdev/prs) — *2026-11-30*
<!-- RECENT_ACTIVITY:END -->"""
        private_events = parse_existing_private_activity(readme_content)
        self.assertEqual(len(private_events), 1)
        self.assertEqual(private_events[0]["repo"]["display_name"], "NFS (NukeFire Script)")
        self.assertEqual(private_events[0]["created_at"][:10], "2026-12-03")
        self.assertTrue(private_events[0]["is_private"])


if __name__ == "__main__":
    unittest.main()
