# Changelog

## [Unreleased]
### Added
- Match a confirmed interface choice to one device, module commit, consent scope and agent revision. No implicit assignment or additional permissions.
- Document the English and German README files and changelog in the v2 module manifest so installed help can locate them.
- Visual architecture overview SVG (`assets/lifecycle-overview.svg`, matching the banner palette, zero external references) and dual Mermaid diagrams (`sequenceDiagram` for assignment correlation and `flowchart TD` for the fail-closed `delete_worker_profile` gate) in both `README.md` and `README_de.md`.
- Complete bilingual reference tables for `ROLE_CONTRACTS`, receipt event schemas, terminal statuses, all 5 `ProfileDeletionRejected` error codes, and verified `open201miles` ecosystem cross-links.
- Quick navigation with reciprocal EN/DE anchors, CI/dependency/typing/network/ecosystem badges, and attribution notice (`Idee & Abnahme: Geiger · Textassistenz: LLM-gestützt`).

### Changed
- Updated stale `pytest` badge (`25 passed` → `26 passed`) and verification date (`2026-12-06` → `2026-12-20`) in `README.md`, `README_de.md`, and `llms.txt` (`Last-checked`), plus added canonical `open201miles/agents-heart` URL and complete contract details in `llms.txt` while keeping version `0.2.0` unchanged.

### Fixed
- Security contact fallback (2026-12-14): private vulnerability reporting is not enabled for this repository and blank issues are disabled, so `SECURITY.md` (EN/DE) now adds a detail-free "Security contact request" issue template as fallback and `CODE_OF_CONDUCT.md` routes conduct reports to a detail-free "Conduct contact request" template instead of the security advisory form. No monitored mailbox; response times are best-effort targets. Contract test `test_contact_fallback_works_while_private_reporting_is_disabled`.
- Aligned `tests/test_metadata.py` manifest visibility assertion (`"public"`) with `ellmos-module.v2.json` and public repository state to restore CI on `main` and unblock Dependabot PRs.
- Raised `[build-system].requires` floor to `setuptools>=77.0.3` for PEP 639 `license` / `license-files` compliance, added `MANIFEST.in` sdist coverage, CWD-safe `tests/conftest.py`, and `Last-checked` metadata in `llms.txt`.
- Replaced undeliverable email addresses in `SECURITY.md` and `CODE_OF_CONDUCT.md` with GitHub Private Vulnerability Reporting (`/security/advisories/new`).

### Added
- Cross-OS CI matrix workflow (`.github/workflows/ci.yml`: Ubuntu/Windows/macOS on Python 3.11–3.13 with `workflow_dispatch` and `contents: read` permissions), Dependabot configuration (`.github/dependabot.yml`), and bilingual issue templates (`.github/ISSUE_TEMPLATE/`).
- Bilingual governance documentation (`CODE_OF_CONDUCT.md`, `SECURITY.md`, `CONTRIBUTING.md`) and LLM entrypoints (`SKILL.md`, `llms.txt`, `llm.txt`).
- Expanded PEP 621 metadata (`keywords`, `[project.urls]`, `[project.optional-dependencies].dev`), hardened `[tool.pytest.ini_options]` without relative `--basetemp`, and standardized `[tool.ruff.lint]` rules in `pyproject.toml`.
- Additional unit and metadata contract tests in `tests/test_agents_heart.py` and `tests/test_metadata.py`.

### Changed
- Cleaned `src/agents_heart/__init__.py` and test imports/type annotations (`UTC`, `dict[str, Any]`) to satisfy `ruff check .` with zero warnings.
- Hardened `.gitignore` with agent directory, lock-cache, marketing-log, and debug artifact patterns.
- Synchronized `README.md` and `README_de.md` with badges, language switchers, installation/testing sections, and governance/LLM references while keeping version `0.2.0` unchanged.

## [0.2.0] - 2026-10-31 / 2026-11-05
### Added
- Standalone package layout (`src/agents_heart/__init__.py`, `pyproject.toml`, `ellmos-module.v2.json`).
- `delete_worker_profile` and `ProfileDeletionRejected` moved into `agents-heart` (Task #2103).
- Release readiness: MIT `LICENSE`, standardized `TODO.md` with status matrix, `.gitignore` release-gate hardening (10/10 PASS).
- PEP 561 typing marker `py.typed` and package data declaration.
- Bilingual documentation: comprehensive English `README.md` and German `README_de.md`.
- Expanded test suite (16 tests) with comprehensive validation logic and contract tests in `tests/test_metadata.py`.
