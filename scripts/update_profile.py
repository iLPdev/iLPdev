#!/usr/bin/env python3
"""
scripts/update_profile.py

Automates:
1. Option A: Self-hosted GitHub overview metrics card (SVG) written to assets/github-metrics.svg.
2. Option B: Dynamic recent public activity feed injected into README.md between marker tags.

Uses strictly Python standard library modules (no third-party dependencies required).
"""

import json
import os
import re
import sys
import urllib.error
import urllib.request
import xml.sax.saxutils as saxutils

USER_AGENT = "iLPdev-Profile-Updater"
DEFAULT_USER = "iLPdev"

LANGUAGE_COLORS = {
    "Lua": "#000080",
    "Python": "#3572A5",
    "PHP": "#4F5D95",
    "JavaScript": "#f1e05a",
    "HTML": "#e34c26",
    "CSS": "#563d7c",
    "C++": "#f34b7d",
    "Shell": "#89e051",
    "Hack": "#878787",
}
DEFAULT_LANG_COLOR = "#58a6ff"


def fetch_json(url, token=None):
    headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github.v3+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[WARN] Failed to fetch {url}: {e}", file=sys.stderr)
        return None


def generate_metrics_svg(user, repos):
    """
    Generates a dark-themed, blue-green accented SVG metrics card (800x200 viewBox).
    """
    login = saxutils.escape(user.get("login", DEFAULT_USER))
    public_repos = user.get("public_repos", 0)
    followers = user.get("followers", 0)
    created_at = user.get("created_at", "")
    member_year = created_at.split("-")[0] if created_at else "2012"

    total_stars = 0
    lang_counts = {}
    for repo in repos or []:
        if repo.get("fork"):
            continue
        total_stars += repo.get("stargazers_count", 0)
        lang = repo.get("language")
        if lang:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1

    # Calculate top languages
    total_lang_repos = sum(lang_counts.values()) or 1
    sorted_langs = sorted(lang_counts.items(), key=lambda x: x[1], reverse=True)[:4]

    # Build language progress items
    lang_elements = []
    y_offset = 65
    for lang, count in sorted_langs:
        pct = int(round((count / total_lang_repos) * 100))
        color = LANGUAGE_COLORS.get(lang, DEFAULT_LANG_COLOR)
        safe_lang = saxutils.escape(lang)
        bar_width = int(round((pct / 100) * 180))

        lang_elements.append(
            f"""
      <g transform="translate(480, {y_offset})">
        <circle cx="6" cy="6" r="5" fill="{color}" />
        <text x="20" y="10" class="label-text">{safe_lang}</text>
        <rect x="130" y="2" width="180" height="8" rx="4" fill="#21262d" />
        <rect x="130" y="2" width="{bar_width}" height="8" rx="4" fill="{color}" />
        <text x="325" y="10" class="pct-text">{pct}%</text>
      </g>"""
        )
        y_offset += 26

    langs_svg = "\n".join(lang_elements)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="200" viewBox="0 0 800 200">
  <defs>
    <style>
      .title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 16px; font-weight: 600; fill: #58a6ff; }}
      .sub-title {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 13px; font-weight: 600; fill: #8b949e; }}
      .stat-val {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 18px; font-weight: 700; fill: #c9d1d9; }}
      .stat-label {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12px; fill: #8b949e; }}
      .label-text {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 12px; font-weight: 500; fill: #c9d1d9; }}
      .pct-text {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; font-size: 11px; fill: #8b949e; }}
    </style>
  </defs>

  <!-- Background card -->
  <rect x="1" y="1" width="798" height="198" rx="10" fill="#0d1117" stroke="#30363d" stroke-width="1.5" />

  <!-- Header -->
  <g transform="translate(25, 32)">
    <path fill="#58a6ff" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>
    <text x="24" y="13" class="title">{login} / GitHub Overview</text>
  </g>

  <!-- Left Column: Primary Stats Grid -->
  <g transform="translate(25, 60)">
    <!-- Stars -->
    <rect x="0" y="0" width="200" height="52" rx="6" fill="#161b22" stroke="#21262d" />
    <text x="16" y="24" class="stat-label">⭐ Total Stars</text>
    <text x="16" y="44" class="stat-val">{total_stars}</text>

    <!-- Repos -->
    <rect x="215" y="0" width="200" height="52" rx="6" fill="#161b22" stroke="#21262d" />
    <text x="231" y="24" class="stat-label">📦 Public Repos</text>
    <text x="231" y="44" class="stat-val">{public_repos}</text>

    <!-- Followers -->
    <rect x="0" y="62" width="200" height="52" rx="6" fill="#161b22" stroke="#21262d" />
    <text x="16" y="86" class="stat-label">👥 Followers</text>
    <text x="16" y="106" class="stat-val">{followers}</text>

    <!-- Member Since -->
    <rect x="215" y="62" width="200" height="52" rx="6" fill="#161b22" stroke="#21262d" />
    <text x="231" y="86" class="stat-label">📅 Member Since</text>
    <text x="231" y="106" class="stat-val">{member_year}</text>
  </g>

  <!-- Divider -->
  <line x1="455" y1="50" x2="455" y2="180" stroke="#21262d" stroke-width="1" />

  <!-- Right Column: Language Distribution -->
  <text x="480" y="52" class="sub-title">Top Languages</text>
{langs_svg}
</svg>"""
    return svg


def format_event(event):
    """
    Formats a single GitHub public event into a clean markdown bullet.
    """
    event_type = event.get("type", "")
    repo = event.get("repo", {})
    repo_name = repo.get("name", "")
    repo_url = f"https://github.com/{repo_name}"
    created_at = event.get("created_at", "").split("T")[0]
    payload = event.get("payload", {})

    if event_type == "PushEvent":
        ref = payload.get("ref", "").replace("refs/heads/", "")
        branch_desc = f" (`{ref}`)" if ref else ""
        return f"- 🔨 Pushed to [`{repo_name}`]({repo_url}){branch_desc} — *{created_at}*"

    elif event_type == "ReleaseEvent":
        action = payload.get("action", "published")
        release = payload.get("release", {})
        tag = release.get("tag_name", "release")
        tag_url = release.get("html_url", repo_url)
        return f"- 🚀 Published release [`{tag}`]({tag_url}) on [`{repo_name}`]({repo_url}) — *{created_at}*"

    elif event_type == "PullRequestEvent":
        action = payload.get("action", "opened")
        pr = payload.get("pull_request", {})
        pr_title = saxutils.escape(pr.get("title", f"PR #{pr.get('number', '')}"))
        pr_url = pr.get("html_url", repo_url)
        return f"- 🔀 {action.capitalize()} PR [`{pr_title}`]({pr_url}) in [`{repo_name}`]({repo_url}) — *{created_at}*"

    elif event_type == "CreateEvent":
        ref_type = payload.get("ref_type", "branch")
        ref = payload.get("ref", "")
        return f"- 🏷️ Created {ref_type} `{ref}` in [`{repo_name}`]({repo_url}) — *{created_at}*"

    elif event_type == "WatchEvent":
        return f"- ⭐ Starred [`{repo_name}`]({repo_url}) — *{created_at}*"

    elif event_type == "ForkEvent":
        forkee = payload.get("forkee", {})
        fork_url = forkee.get("html_url", repo_url)
        return f"- 🍴 Forked [`{repo_name}`]({fork_url}) — *{created_at}*"

    return f"- 📌 Activity in [`{repo_name}`]({repo_url}) — *{created_at}*"


def update_readme_content(original_readme, new_activity_md):
    """
    Replaces content between <!-- RECENT_ACTIVITY:START --> and <!-- RECENT_ACTIVITY:END -->.
    """
    pattern = r"(<!-- RECENT_ACTIVITY:START -->)(.*?)(<!-- RECENT_ACTIVITY:END -->)"
    replacement = f"\\1\n{new_activity_md}\n\\3"
    if re.search(pattern, original_readme, flags=re.DOTALL):
        return re.sub(pattern, replacement, original_readme, flags=re.DOTALL)
    return original_readme


def run(username=DEFAULT_USER):
    token = os.environ.get("GITHUB_TOKEN")
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    assets_dir = os.path.join(root_dir, "assets")
    readme_path = os.path.join(root_dir, "README.md")

    os.makedirs(assets_dir, exist_ok=True)

    print(f"[INFO] Fetching user profile data for {username}...")
    user_data = fetch_json(f"https://api.github.com/users/{username}", token=token)
    if not user_data:
        print("[ERROR] Could not fetch user data. Preserving current state.", file=sys.stderr)
        return 1

    print(f"[INFO] Fetching public repos for {username}...")
    repos_data = fetch_json(f"https://api.github.com/users/{username}/repos?per_page=100", token=token) or []

    # 1. Option A: Generate metrics SVG
    print("[INFO] Generating assets/github-metrics.svg...")
    svg_content = generate_metrics_svg(user_data, repos_data)
    svg_path = os.path.join(assets_dir, "github-metrics.svg")
    with open(svg_path, "w", encoding="utf-8") as f:
        f.write(svg_content)
    print(f"[SUCCESS] Wrote metrics SVG to {svg_path}")

    # 2. Option B: Update README recent activity
    print(f"[INFO] Fetching recent public events for {username}...")
    events = fetch_json(f"https://api.github.com/users/{username}/events/public?per_page=20", token=token) or []

    formatted_events = []
    seen_keys = set()
    for ev in events:
        # Deduplicate same repo + date
        key = (ev.get("type"), ev.get("repo", {}).get("name"), ev.get("created_at", "")[:10])
        if key in seen_keys:
            continue
        seen_keys.add(key)
        formatted_events.append(format_event(ev))
        if len(formatted_events) >= 5:
            break

    activity_md = "\n".join(formatted_events) if formatted_events else "- *No recent public activity recorded.*"

    if os.path.exists(readme_path):
        print("[INFO] Updating README.md with recent activity...")
        with open(readme_path, "r", encoding="utf-8") as f:
            readme_text = f.read()

        updated_readme = update_readme_content(readme_text, activity_md)
        if updated_readme != readme_text:
            with open(readme_path, "w", encoding="utf-8") as f:
                f.write(updated_readme)
            print("[SUCCESS] Updated README.md recent activity section.")
        else:
            print("[INFO] README.md activity section is already up to date.")

    return 0


if __name__ == "__main__":
    sys.exit(run())
