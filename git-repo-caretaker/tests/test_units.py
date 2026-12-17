"""
tests/test_units.py – TDD unit tests for previously uncovered modules.

Raises coverage for: github_client (pagination, retries, branch helpers),
personal_assistant (digest/backup/agenda logic), scheduler job wiring,
readme_bot metadata/pr flow, dependency_bot helpers, run.py CLI dispatch.
All network calls are mocked — tests are deterministic, no keys needed.
"""

import argparse
import json
from unittest.mock import MagicMock, patch

import pytest

# ─── github_client ─────────────────────────────────────────────────────────────


class TestGitHubClientTransport:
    def test_request_retries_on_429_then_succeeds(self, monkeypatch):
        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        r429 = MagicMock(status_code=429, headers={"Retry-After": "0"}, content=b"{}")
        r429.json.return_value = {}
        r200 = MagicMock(status_code=200, headers={}, content=b'{"ok":1}')
        r200.json.return_value = {"ok": 1}
        r200.raise_for_status = MagicMock()
        with patch("requests.get", side_effect=[r429, r200]) as mock_get, patch("time.sleep"):
            assert gh._request("GET", "/x") == {"ok": 1}
        assert mock_get.call_count == 2

    def test_request_raises_after_exhausting_retries(self, monkeypatch):
        import requests as req

        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        bad = MagicMock(status_code=500, headers={}, content=b"{}")
        bad.json.return_value = {}
        bad.raise_for_status.side_effect = req.HTTPError(response=bad)
        with patch("requests.get", return_value=bad), patch("time.sleep"), pytest.raises(req.HTTPError):
            gh._request("GET", "/x")

    def test_list_open_issues_paginates_and_filters_prs(self, monkeypatch):
        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        page1 = [{"number": i, "title": f"i{i}"} for i in range(100)] + [{"number": 200, "pull_request": {}}]
        page2 = [{"number": 101, "title": "last"}]
        with patch.object(gh, "_get", side_effect=[page1, page2]) as mock_get:
            issues = gh.list_open_issues("owner/repo")
        assert len(issues) == 101  # 100 + 1, PR filtered out
        assert mock_get.call_count == 2
        assert mock_get.call_args_list[1][1]["params"]["page"] == 2

    def test_list_open_prs_paginates(self, monkeypatch):
        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        page1 = [{"number": i} for i in range(100)]
        page2 = [{"number": 100}]
        with patch.object(gh, "_get", side_effect=[page1, page2]):
            prs = gh.list_open_prs("owner/repo")
        assert len(prs) == 101

    def test_create_branch_conflict_returns_empty(self, monkeypatch):
        import requests as req

        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        with patch.object(gh, "_get", return_value={"object": {"sha": "abc"}}):
            mock_resp = MagicMock(status_code=422)
            with patch.object(
                gh, "_post", side_effect=req.HTTPError(response=mock_resp)
            ):
                assert gh.create_branch("owner/repo", "existing") == {}

    def test_branch_exists_true_false(self, monkeypatch):
        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        with patch.object(gh, "_get", return_value={"ref": "refs/heads/x"}):
            assert gh.branch_exists("owner/repo", "x") is True
        import requests as req

        mock_resp = MagicMock(status_code=404)
        with patch.object(gh, "_get", side_effect=req.HTTPError(response=mock_resp)):
            assert gh.branch_exists("owner/repo", "missing") is False

    def test_ensure_labels_exist_creates_only_missing(self, monkeypatch):
        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        existing = [{"name": "bug"}, {"name": "enhancement"}]
        created = []
        with (
            patch.object(gh, "_get", return_value=existing),
            patch.object(gh, "_post", side_effect=lambda path, body: created.append(body["name"]) or {}),
        ):
            gh.ensure_labels_exist("owner/repo")
        assert set(created) >= {"question", "security", "bot"}

    def test_update_file_includes_sha_when_exists(self, monkeypatch):
        monkeypatch.setenv("GH_TOKEN", "t")
        import github_client as gh

        with (
            patch.object(gh, "get_file_sha", return_value="sha123"),
            patch.object(gh, "_put", return_value={"ok": True}) as mock_put,
        ):
            gh.update_file("owner/repo", "f.txt", "hello", "msg", "main")
        body = mock_put.call_args[0][1]
        assert body["sha"] == "sha123"
        assert body["content"]  # base64


# ─── personal_assistant ───────────────────────────────────────────────────────


class TestPersonalAssistant:
    def test_digest_no_issues_short_circuits_without_llm(self, monkeypatch):
        import personal_assistant as pa

        with patch.object(pa.gh, "list_open_issues", return_value=[]):
            result = pa.daily_todo_digest("owner/repo", "alice")
        assert result["action"] == "no_issues"
        assert "alice" in result["digest"]

    def test_digest_assigned_filtering(self, monkeypatch):
        import personal_assistant as pa

        issues = [
            {"number": 1, "title": "A", "assignees": [{"login": "alice"}], "labels": []},
            {"number": 2, "title": "B", "assignees": [{"login": "bob"}], "labels": []},
        ]
        with (
            patch.object(pa.gh, "list_open_issues", return_value=issues),
            patch.object(pa, "call_llm", return_value="digest text") as mock_llm,
        ):
            result = pa.daily_todo_digest("owner/repo", "alice")
        assert result["issue_count"] == 1
        assert result["action"] == "generated"
        assert "#1" in mock_llm.call_args[0][0]

    def test_release_summary_no_release(self, monkeypatch):
        import personal_assistant as pa

        with patch.object(pa.gh, "get_latest_release", return_value=None):
            assert pa.release_summary("owner/repo")["action"] == "no_release"

    def test_backup_missing_dir(self):
        import personal_assistant as pa

        result = pa.backup_notebooks("/no/such/dir/here", "owner/backups")
        assert "error" in result and result["action"] == "none"

    def test_backup_zips_and_pushes(self, tmp_path, monkeypatch):
        import personal_assistant as pa

        (tmp_path / "a.ipynb").write_text("{}")
        (tmp_path / "b.py").write_text("print(1)")
        (tmp_path / "c.txt").write_text("not included")
        with (
            patch.object(pa.gh, "get_file_sha", return_value=None),
            patch.object(pa.gh, "_put", return_value={}) as mock_put,
        ):
            result = pa.backup_notebooks(str(tmp_path), "owner/backups")
        assert result["action"] == "backed_up"
        assert result["files_backed_up"] == 2
        assert result["path"].startswith("backups/")
        assert mock_put.call_args[0][0].endswith(".zip")

    def test_meeting_agenda_lists_prs_and_issues(self, monkeypatch):
        import personal_assistant as pa

        prs = [{"number": 7, "title": "Fix", "user": {"login": "alice"}}]
        issues = [{"number": 3, "title": "Bug", "labels": [{"name": "bug"}]}]
        with (
            patch.object(pa.gh, "list_open_prs", return_value=prs),
            patch.object(pa.gh, "list_open_issues", return_value=issues),
            patch.object(pa, "call_llm", return_value="agenda") as mock_llm,
        ):
            result = pa.meeting_agenda("owner/repo")
        assert result["agenda"] == "agenda"
        prompt = mock_llm.call_args[0][0]
        assert "#7" in prompt and "#3" in prompt

    def test_send_digest_email_skipped_when_unconfigured(self, monkeypatch):
        import personal_assistant as pa

        for var in ("SMTP_USER", "SMTP_PASS", "DIGEST_EMAIL"):
            monkeypatch.delenv(var, raising=False)
        assert pa._send_digest_email("u", "d", "date") is None  # no raise


# ─── scheduler ────────────────────────────────────────────────────────────────


class TestScheduler:
    def test_build_scheduler_registers_jobs(self, monkeypatch):
        import scheduler

        monkeypatch.setenv("CONFIG_PATH", "/nonexistent/config.yaml")
        sched = scheduler.build_scheduler()
        jobs = {j.id for j in sched.get_jobs()}
        assert {"readme_update", "triage_all", "dep_check", "daily_digest"} <= jobs

    def test_build_scheduler_adds_backup_when_enabled(self, monkeypatch, tmp_path):
        import scheduler

        cfg = tmp_path / "config.yaml"
        cfg.write_text("backup:\n  enabled: true\n  local_dir: /x\n  github_repo: o/b\n")
        monkeypatch.setenv("CONFIG_PATH", str(cfg))
        sched = scheduler.build_scheduler()
        assert "backup" in {j.id for j in sched.get_jobs()}

    def test_run_readme_without_repo_logs_and_returns(self, monkeypatch):
        import scheduler

        monkeypatch.setenv("CONFIG_PATH", "/nonexistent/config.yaml")
        monkeypatch.delenv("GITHUB_REPO", raising=False)
        assert scheduler._run_readme() is None  # returns quietly


# ─── readme_bot flow ─────────────────────────────────────────────────────────


class TestReadmeBotFlow:
    def test_run_skips_when_similar(self, monkeypatch):
        import readme_bot

        monkeypatch.setenv("GH_TOKEN", "test")
        meta = {"name": "repo", "description": "d", "stars": 1, "forks": 1, "language": "Python"}
        with (
            patch.object(readme_bot, "extract_repo_metadata", return_value=meta),
            patch.object(readme_bot.gh, "get_file_content", return_value="README OLD"),
            patch.object(readme_bot, "generate_readme", return_value="README OLD"),  # identical
        ):
            result = readme_bot.run("owner/repo", "main", force=False)
        assert result["action"] == "skipped"

    def test_push_readme_pr_branch_and_pr_sequence(self, monkeypatch):
        import readme_bot

        monkeypatch.setenv("GH_TOKEN", "test")
        calls = []
        with (
            patch.object(
                readme_bot.gh, "create_branch", side_effect=lambda r, b, from_branch="main": calls.append(("branch", b))
            ),
            patch.object(
                readme_bot.gh, "update_file", side_effect=lambda r, p, c, m, br: calls.append(("update", p, br))
            ),
            patch.object(
                readme_bot.gh, "create_pr", side_effect=lambda r, t, body, head, base="main": calls.append(("pr", head))
            ),
        ):
            url = readme_bot.push_readme_pr("owner/repo", "# NEW", "main")
        assert url == "https://github.com/owner/repo/pull/none"
        assert calls[0][0] == "branch" and calls[-1][0] == "pr"

    def test_extract_repo_metadata_shapes_payload(self, monkeypatch):
        import readme_bot

        monkeypatch.setenv("GH_TOKEN", "test")
        repo_data = {
            "name": "repo",
            "description": "desc",
            "stargazers_count": 5,
            "forks_count": 2,
            "language": "Python",
            "default_branch": "main",
            "license": {"spdx_id": "MIT"},
            "topics": ["ai"],
            "html_url": "https://github.com/owner/repo",
        }
        with (
            patch.object(readme_bot.gh, "get_repo", return_value=repo_data),
            patch.object(readme_bot.gh, "get_file_content", return_value=""),
        ):
            meta = readme_bot.extract_repo_metadata("owner/repo", "main")
        assert meta["name"] == "repo" and meta["stars"] == 5 and meta["license"] == "MIT"


# ─── dependency_bot helpers ──────────────────────────────────────────────────


class TestDependencyBotHelpers:
    def test_parse_pyproject_toml(self):
        from dependency_bot import _parse_pyproject_toml

        content = '[project]\ndependencies = [\n  "fastapi>=0.111.0",\n  "requests==2.31.0",\n]\n'
        deps = _parse_pyproject_toml(content)
        assert deps["fastapi"] == ">=0.111.0"
        assert deps["requests"] == "2.31.0"

    def test_bump_package_json(self):
        from dependency_bot import Dependency, _bump_package_json

        content = json.dumps({"dependencies": {"react": "^18.0.0"}})
        dep = Dependency("react", "18.0.0", "18.2.0", "node")
        out = json.loads(_bump_package_json(content, dep))
        assert out["dependencies"]["react"] == "^18.2.0"

    def test_changelog_url(self):
        from dependency_bot import _changelog_url

        assert "pypi.org" in _changelog_url("requests", "1", "2", "python")
        assert "npmjs.com" in _changelog_url("react", "17", "18", "node")

    def test_generate_update_summary_mentions_versions(self):
        from dependency_bot import generate_update_summary

        s = generate_update_summary("requests", "2.28.0", "2.31.0", "python")
        assert "2.28.0" in s and "2.31.0" in s and "requests" in s


# ─── run.py CLI dispatch ─────────────────────────────────────────────────────


class TestCli:
    def test_dispatch_triage_issue(self, monkeypatch, capsys):
        import run

        args = argparse.Namespace(cmd="triage", repo="owner/repo", all=False, issue=42, pr=None)
        monkeypatch.setattr("triage_bot.triage_issue", lambda r, n: {"issue": n})
        run.cmd_triage(args)
        out = capsys.readouterr().out
        assert '"issue": 42' in out

    def test_dispatch_triage_requires_selector(self, monkeypatch):
        import run

        args = argparse.Namespace(cmd="triage", repo="owner/repo", all=False, issue=None, pr=None)
        monkeypatch.setattr("triage_bot.triage_issue", lambda r, n: {})
        with pytest.raises(SystemExit):
            run.cmd_triage(args)

    def test_scan_writes_md_and_summary(self, monkeypatch, tmp_path, capsys):
        import run

        report = {
            "repo": "owner/name",
            "score": 42,
            "grade": "C",
            "detected": [{"type": "backend", "label": "Backend", "primary": True}],
            "findings": [{"severity": "P0", "title": "t", "path": "p"}],
            "audit_md": "# AUDIT",
        }
        args = argparse.Namespace(repo="owner/name", branch="main", md=str(tmp_path / "A.md"), open_pr=False, yes=False)
        monkeypatch.setattr("run.repo_scanner.scan_repo", lambda *a, **k: report)
        run.cmd_scan(args)
        assert "# AUDIT" in (tmp_path / "A.md").read_text()
        out = capsys.readouterr().out
        assert '"score": "42/100 (C)"' in out
