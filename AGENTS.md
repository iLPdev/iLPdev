# AGENTS.md — iLPdev (GitHub Profile)

GitHub profile README generator repo.

## Workflow
- Generator: `scripts/update_profile.py` — edits the root `README.md`
  (badges, stack table, pinned projects). Run it; do not hand-edit generated
  sections when the generator covers them.
- Gate: `./scripts/verify.sh` MUST pass before every commit/push — it asserts
  README structure and that generator output is in sync.

## Conventions
- First-name-only identity: repos, README, and commits use `ian` / first-name
  conventions only — no full name in digital surfaces.
- Conventional Commits + immediate `git push`.