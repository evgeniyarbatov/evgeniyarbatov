# Profile repository

`README.md` is the GitHub profile page. The rest is the upkeep check that the other public repositories call from their `upkeep` workflow.

- `.github/workflows/upkeep.yml`: reusable workflow, used by callers at `@main`. A breaking change here fails every repository.
- `.github/workflows/self-check.yml`: runs the check on this repository, using the branch's own version.
- `upkeep/check_docs.py`: finds broken Markdown links and documented `make` targets that don't exist. Standard library only. `ROADMAP.md` files and `plans/` folders may name future targets.
- Unused Python code is found by vulture; each repository keeps its exceptions in `[tool.vulture]` in `pyproject.toml`.

Run it on a checkout with `python3 upkeep/check_docs.py <path>`.

## Keep the profile current

- Link live sites first. Remove a project when it is archived, and add new public ones.
- Match each line to the repository's own description.
