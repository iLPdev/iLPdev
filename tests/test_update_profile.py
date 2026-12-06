import os
import unittest
import xml.etree.ElementTree as ET

# We will import from scripts.update_profile
import sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scripts.update_profile import (
    generate_metrics_svg,
    format_event,
    update_readme_content,
)


class TestProfileUpdater(unittest.TestCase):
    def setUp(self):
        self.mock_user = {
            "login": "iLPdev",
            "name": "iLPdev",
            "public_repos": 13,
            "followers": 5,
            "created_at": "2012-02-15T00:00:00Z",
        }
        self.mock_repos = [
            {"name": "discMapper", "stargazers_count": 8, "language": "Lua", "fork": False},
            {"name": "prs", "stargazers_count": 0, "language": "Lua", "fork": False},
            {"name": "disclaim", "stargazers_count": 1, "language": "PHP", "fork": False},
            {"name": "python-tool", "stargazers_count": 2, "language": "Python", "fork": False},
        ]

    def test_generate_metrics_svg_valid_xml(self):
        svg_content = generate_metrics_svg(self.mock_user, self.mock_repos)
        self.assertIn("<svg", svg_content)
        self.assertIn("</svg>", svg_content)
        self.assertIn("Total Stars", svg_content)
        self.assertIn("11", svg_content)  # 8 + 0 + 1 + 2 = 11 stars
        self.assertIn("Lua", svg_content)

        # Verify it parses as well-formed XML
        root = ET.fromstring(svg_content)
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")

    def test_format_push_event(self):
        event = {
            "type": "PushEvent",
            "repo": {"name": "iLPdev/prs", "url": "https://api.github.com/repos/iLPdev/prs"},
            "payload": {"ref": "refs/heads/main"},
            "created_at": "2026-11-30T01:33:02Z",
        }
        formatted = format_event(event)
        self.assertIn("iLPdev/prs", formatted)
        self.assertIn("main", formatted)
        self.assertIn("2026-11-30", formatted)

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


if __name__ == "__main__":
    unittest.main()
