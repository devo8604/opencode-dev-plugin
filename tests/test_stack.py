import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class StackTests(unittest.TestCase):
    def test_validator_passes(self):
        result = subprocess.run([sys.executable, str(ROOT / "scripts/validate.py")], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_required_scenarios_exist(self):
        suite = json.loads((ROOT / "evals/scenarios.json").read_text())
        self.assertEqual(len(suite["scenarios"]), 10)
        self.assertEqual(len({item["id"] for item in suite["scenarios"]}), 10)

    def test_scorer_accepts_complete_results(self):
        scenarios = json.loads((ROOT / "evals/scenarios.json").read_text())["scenarios"]
        result = {"system": "simplified", "model": "fixture", "environment": {"opencode_version": "1.18.15", "runtime": "fixture", "model_artifact": "fixture", "quantization": "none", "context_limit": 32768}, "runs": []}
        for item in scenarios:
            result["runs"].append({"scenario_id": item["id"], "completed": True, "correct": True, "tests_passed": True, "tool_calls": 4, "file_reads": 3, "unnecessary_file_reads": 0, "prompt_tokens": 2000, "generated_tokens": 500, "agent_invocations": 1, "hallucinated_actions": 0, "elapsed_seconds": 10})
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "result.json"
            path.write_text(json.dumps(result))
            proc = subprocess.run([sys.executable, str(ROOT / "evals/score.py"), str(path)], text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["status"], "valid")

    def test_delegation_is_denied_by_default(self):
        config = json.loads((ROOT / "opencode.json").read_text())
        self.assertEqual(config["permission"]["task"], "deny")
        coordinator = (ROOT / ".opencode/agents/coordinator.md").read_text()
        self.assertIn('"*": deny', coordinator)
        self.assertIn("reviewer: allow", coordinator)
        self.assertIn("worker: ask", coordinator)

    def test_global_plugin_registers_agents_and_commands_without_changing_default(self):
        script = """
import plugin from './src/index.js';
const config = { default_agent: 'build', agent: {}, command: {} };
const hooks = await plugin();
await hooks.config(config);
console.log(JSON.stringify(config));
"""
        proc = subprocess.run(
            ["node", "--input-type=module", "--eval", script],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        config = json.loads(proc.stdout)
        self.assertEqual(config["default_agent"], "build")
        self.assertEqual(config["agent"]["coordinator"]["mode"], "primary")
        self.assertEqual(config["agent"]["coordinator"]["permission"]["todowrite"], "allow")
        self.assertEqual(config["agent"]["coordinator"]["permission"]["devo_plan_complete"], "allow")
        self.assertEqual(config["agent"]["coordinator"]["permission"]["devo_security_report"], "allow")
        self.assertEqual(config["agent"]["reviewer"]["permission"]["edit"], "deny")
        self.assertEqual(config["agent"]["reviewer"]["permission"]["todowrite"], "deny")
        self.assertEqual(config["agent"]["tdd-tester"]["permission"]["bash"], "deny")
        self.assertEqual(config["agent"]["tdd-coder"]["permission"]["bash"], "deny")
        self.assertIn("devo-bootstrap", config["command"])
        self.assertEqual(config["command"]["devo-bootstrap"]["agent"], "coordinator")
        self.assertIn("devo_bootstrap_project", config["command"]["devo-bootstrap"]["template"])
        self.assertNotIn("Toolkit bootstrap script:", config["command"]["devo-bootstrap"]["template"])
        self.assertIn("devo-plugin-help", config["command"])
        self.assertEqual(config["command"]["devo-plugin-help"]["subtask"], False)
        self.assertIn("complete project plan", config["command"]["devo-plugin-help"]["template"])
        self.assertIn("devo-plan", config["command"])
        self.assertIn("native todo list", config["command"]["devo-plan"]["template"])
        self.assertIn("next pending item", config["command"]["devo-implement"]["template"])
        self.assertNotIn("devo-fix", config["command"])
        self.assertNotIn("devo-tdd", config["command"])
        self.assertIn("devo-status", config["command"])
        for old_name in ["bootstrap", "debug", "fix", "govcloud", "implement", "plan", "review", "security", "tdd"]:
            self.assertNotIn(old_name, config["command"])

    def test_plugin_registers_bounded_document_extraction_tool(self):
        script = """
import plugin from './src/index.js';
const hooks = await plugin();
const definition = hooks.tool.extract_document;
console.log(JSON.stringify({description: definition.description, hasExecute: typeof definition.execute === 'function'}));
"""
        proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertTrue(result["hasExecute"])
        self.assertIn("DOCX", result["description"])
        self.assertIn("truncation", result["description"])

    def test_bootstrap_tool_defaults_to_active_project_without_script_discovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            script = f"""
import plugin from './src/index.js';
const hooks = await plugin({{ directory: {json.dumps(tmp)} }});
const definition = hooks.tool.devo_bootstrap_project;
const result = await definition.execute(
  {{ target: '.', action: 'preview', force: false }},
  {{ directory: {json.dumps(tmp)}, abort: new AbortController().signal, ask: async () => {{}}, metadata: () => {{}} }}
);
console.log(result.output);
"""
            proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            report = json.loads(proc.stdout)
            self.assertEqual(report["status"], "dry-run")
            self.assertEqual(Path(report["project"]).resolve(), Path(tmp).resolve())

    def test_plan_state_parser_builds_canonical_current_milestone_todos(self):
        script = """
import { parsePlan } from './src/plan-state.js';
const state = parsePlan(`<!-- devo-plan-schema: 1 -->
Plan ID: urn:uuid:test
Updated: 2026-08-13
Status: active
### M1 — Core
- [x] [M1-01] Finished
  - Acceptance: Done
  - Verification: pytest first
  - Delivery: TDD
  - Evidence: 1 passed
  - Blocked: No
### M2 — UI
- [ ] [M2-01] Build view
  - Acceptance: View renders
  - Verification: npm test -- view
  - Delivery: TDD
  - Evidence: Not run.
  - Blocked: No
- [ ] [M2-02] Write guide
  - Acceptance: Guide is accurate
  - Verification: markdownlint README.md
  - Delivery: direct
  - Evidence: Not run.
  - Blocked: No`);
console.log(JSON.stringify(state));
"""
        proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        state = json.loads(proc.stdout)
        self.assertTrue(state["valid"])
        self.assertEqual(state["milestone"], "M2 — UI")
        self.assertEqual([item["content"].split("]")[0] + "]" for item in state["todos"]], ["[M2-01]", "[M2-02]"])
        self.assertEqual(state["todos"][0]["priority"], "high")

    def test_plan_state_rejects_unstructured_prose_and_command_injects_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "PLAN.md").write_text("<!-- devo-plan-schema: 1 -->\nPlan ID: prose-only\n## Milestones\n### M1\nDo work.\n")
            script = f"""
import plugin from './src/index.js';
const hooks = await plugin({{ directory: {json.dumps(tmp)} }});
const output = {{ parts: [] }};
await hooks['command.execute.before']({{ command: 'devo-status', sessionID: 's', arguments: '' }}, output);
console.log(JSON.stringify({{ tool: Boolean(hooks.tool.devo_plan_state), text: output.parts[0].text }}));
"""
            proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            result = json.loads(proc.stdout)
            self.assertTrue(result["tool"])
            self.assertIn("no structured plan items", result["text"])
            self.assertIn("Do not infer state from native todos", result["text"])
            self.assertIn("Acceptance: Observable result", result["text"])

    def test_plan_state_accepts_unbulleted_fields_and_normalizes_manual_delivery(self):
        script = """
import { parsePlan } from './src/plan-state.js';
const state = parsePlan(`<!-- devo-plan-schema: 1 -->
Plan ID: urn:uuid:tolerant
Updated: 2026-08-13
Status: active
### M2 — Service
- [ ] [M2-01] Implement endpoint
    Acceptance: Endpoint responds
    Verification: pytest tests/test_api.py
    Delivery: Manual
    Evidence: Not run.
    Blocked: No.`);
console.log(JSON.stringify(state));
"""
        proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        state = json.loads(proc.stdout)
        self.assertTrue(state["valid"], state["errors"])
        self.assertEqual(state["items"][0]["delivery"], "direct")
        self.assertNotIn("format_example", state)

    def test_plan_completion_tool_records_evidence_and_advances_next_item(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "PLAN.md").write_text("""<!-- devo-plan-schema: 1 -->
# Project Plan
Plan ID: urn:uuid:advance
Updated: 2026-08-12
Status: active
## Milestones
### M1 — Core
- [ ] [M1-01] First behavior
  - Acceptance: First works
  - Verification: pytest first
  - Delivery: TDD
  - Evidence: Not run.
  - Blocked: No.
- [ ] [M1-02] Second behavior
  - Acceptance: Second works
  - Verification: pytest second
  - Delivery: TDD
  - Evidence: Not run.
  - Blocked: No.
## Current state
Completed: None.
Next: First behavior.
Blocked: None.
Risks: None.
""")
            script = f"""
import plugin from './src/index.js';
const hooks = await plugin({{ directory: {json.dumps(tmp)} }});
const result = await hooks.tool.devo_plan_complete.execute(
  {{ item_id: 'M1-01', evidence: 'pytest first: 1 passed' }},
  {{ directory: {json.dumps(tmp)} }}
);
console.log(result.output);
"""
            proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            state = json.loads(proc.stdout)
            self.assertTrue(state["valid"], state["errors"])
            self.assertEqual(state["items"][0]["status"], "completed")
            self.assertEqual(state["items"][0]["evidence"], "pytest first: 1 passed")
            self.assertEqual([todo["content"].split("]")[0] + "]" for todo in state["todos"]], ["[M1-02]"])
            plan = Path(tmp, "PLAN.md").read_text()
            self.assertIn("- [x] [M1-01] First behavior", plan)
            self.assertIn("Completed: M1-01.", plan)
            self.assertIn("Next: [M1-02] Second behavior.", plan)

    def test_document_extractor_reads_docx_and_xlsx_with_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            docx = tmp_path / "brief.docx"
            with zipfile.ZipFile(docx, "w") as archive:
                archive.writestr(
                    "word/document.xml",
                    '<w:document xmlns:w="urn:w"><w:body><w:p><w:r><w:t>Quarterly summary</w:t></w:r></w:p></w:body></w:document>',
                )
            doc = subprocess.run(
                [sys.executable, str(ROOT / "scripts/extract_document.py"), str(docx), "--max-chars", "1000"],
                text=True,
                capture_output=True,
            )
            self.assertEqual(doc.returncode, 0, doc.stdout + doc.stderr)
            self.assertEqual(json.loads(doc.stdout.splitlines()[0])["format"], "docx")
            self.assertIn("Quarterly summary", doc.stdout)

            xlsx = tmp_path / "metrics.xlsx"
            with zipfile.ZipFile(xlsx, "w") as archive:
                archive.writestr(
                    "xl/worksheets/sheet1.xml",
                    '<worksheet xmlns="urn:x"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>Revenue</t></is></c><c r="B1"><v>42</v></c></row></sheetData></worksheet>',
                )
            sheet = subprocess.run(
                [sys.executable, str(ROOT / "scripts/extract_document.py"), str(xlsx), "--max-chars", "1000"],
                text=True,
                capture_output=True,
            )
            self.assertEqual(sheet.returncode, 0, sheet.stdout + sheet.stderr)
            self.assertIn("Revenue\t42", sheet.stdout)

    def test_document_extractor_reports_truncation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "large.txt"
            path.write_text("x" * 1500)
            proc = subprocess.run(
                [sys.executable, str(ROOT / "scripts/extract_document.py"), str(path), "--max-chars", "1000"],
                text=True,
                capture_output=True,
            )
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            metadata = json.loads(proc.stdout.splitlines()[0])
            self.assertTrue(metadata["truncated"])
            self.assertEqual(metadata["returned_characters"], 1000)

    def test_tdd_path_ownership_is_enforced_by_content_type(self):
        script = """
import { enforceTddOwnership, isCodeTestPath } from './src/tdd-ownership.js';
const results = {};
results.pytest = isCodeTestPath('tests/test_rate_limit.py');
results.jest = isCodeTestPath('src/rate-limit.spec.ts');
results.docs = isCodeTestPath('tests/README.md');
results.source = isCodeTestPath('src/rate_limit.py');
for (const [name, agent, path] of [
  ['testerSource', 'tdd-tester', 'src/rate_limit.py'],
  ['testerDocs', 'tdd-tester', 'tests/README.md'],
  ['coderTest', 'tdd-coder', 'tests/test_rate_limit.py'],
]) {
  try { enforceTddOwnership(agent, 'edit', { filePath: path }); results[name] = false; }
  catch { results[name] = true; }
}
enforceTddOwnership('tdd-tester', 'edit', { filePath: 'tests/test_rate_limit.py' });
enforceTddOwnership('tdd-coder', 'edit', { filePath: 'src/rate_limit.py' });
console.log(JSON.stringify(results));
"""
        proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result, {"pytest": True, "jest": True, "docs": False, "source": False, "testerSource": True, "testerDocs": True, "coderTest": True})

    def test_dependency_versions_require_current_primary_evidence(self):
        coordinator = (ROOT / ".opencode/agents/coordinator.md").read_text()
        research = (ROOT / ".opencode/skills/research-current-docs/SKILL.md").read_text()
        plan = (ROOT / ".opencode/commands/devo-plan.md").read_text()
        implement = (ROOT / ".opencode/commands/devo-implement.md").read_text()
        self.assertIn("Treat model memory as a lead, never evidence", coordinator)
        self.assertIn("newest compatible stable", coordinator)
        self.assertIn("officially designated LTS", research)
        self.assertIn("pinned older version", research)
        self.assertIn("retrieved: YYYY-MM-DD", research)
        self.assertIn("version/source/compatibility evidence", plan)
        self.assertIn("confirm the plan's version evidence", implement)

    def test_implement_routes_code_behavior_through_tdd_plan_item(self):
        implement = (ROOT / ".opencode/commands/devo-implement.md").read_text()
        tdd_skill = (ROOT / ".opencode/skills/tdd/SKILL.md").read_text()
        plan = (ROOT / ".opencode/commands/devo-plan.md").read_text()
        self.assertIn("changes executable code behavior", implement)
        self.assertIn("tester-owned RED", implement)
        self.assertIn("no meaningful automated test", implement)
        self.assertIn("next pending code-behavior", tdd_skill)
        self.assertIn("dependency-version evidence", tdd_skill)
        self.assertIn("Mark executable-behavior items for TDD", plan)

    def run_bootstrap(self, project, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts/bootstrap.py"), str(project), *args],
            text=True,
            capture_output=True,
        )

    def test_bootstrap_dry_run_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            proc = self.run_bootstrap(project, "--dry-run")
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["status"], "dry-run")
            self.assertEqual(list(project.iterdir()), [])

    def test_bootstrap_merges_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            (project / "AGENTS.md").write_text("# Project rules\n\nKeep this rule.\n")
            (project / "opencode.json").write_text(json.dumps({"model": "local/model", "permission": {"bash": "ask"}}))
            first = self.run_bootstrap(project)
            self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
            self.assertIn("Keep this rule.", (project / "AGENTS.md").read_text())
            config = json.loads((project / "opencode.json").read_text())
            self.assertEqual(config["model"], "local/model")
            self.assertEqual(config["permission"]["bash"], "ask")
            self.assertEqual(config["default_agent"], "coordinator")
            plan = (project / "PLAN.md").read_text()
            self.assertIn("<!-- devo-plan-schema: 1 -->", plan)
            self.assertRegex(plan, r"Plan ID: urn:uuid:[0-9a-f-]{36}")
            self.assertTrue((project / ".opencode/skills/security/SKILL.md").is_file())
            receipt = json.loads((project / ".opencode/local-engineering-install.json").read_text())
            identities = {item["asset_id"] for item in receipt["assets"]}
            self.assertIn("agent.coordinator", identities)
            self.assertIn("skill.security", identities)
            for item in receipt["assets"]:
                self.assertEqual(len(item["source_sha256"]), 64)
                self.assertEqual(item["source_sha256"], item["installed_sha256"])
            second = self.run_bootstrap(project)
            self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
            report = json.loads(second.stdout)
            self.assertTrue(all(item["action"] == "unchanged" for item in report["assets"]))
            self.assertEqual(report["config"], "unchanged")
            self.assertEqual(report["guidance"], "unchanged")
            self.assertEqual(report["plan"], "preserved")

    def test_bootstrap_preserves_existing_plan_by_content_not_filename(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            custom = "# PLAN.md is user-owned\n\nNo Devo identity here.\n"
            (project / "PLAN.md").write_text(custom)
            installed = self.run_bootstrap(project)
            self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
            self.assertEqual((project / "PLAN.md").read_text(), custom)
            self.assertEqual(json.loads(installed.stdout)["plan"], "preserved")

    def test_plan_commands_require_content_identity_and_verified_updates(self):
        plan = (ROOT / ".opencode/commands/devo-plan.md").read_text()
        implement = (ROOT / ".opencode/commands/devo-implement.md").read_text()
        self.assertIn("filename alone is not identity", plan)
        self.assertIn("Plan ID", implement)
        self.assertIn("exact command and result", implement)
        self.assertIn("RED/GREEN/regression evidence", (ROOT / ".opencode/skills/tdd/SKILL.md").read_text())

    def test_security_command_is_bounded_evidence_driven_and_read_only(self):
        command = (ROOT / ".opencode/commands/devo-security.md").read_text()
        skill = (ROOT / ".opencode/skills/security/SKILL.md").read_text()
        self.assertIn("standard", command)
        self.assertIn("deep", command)
        self.assertIn("remain read-only", command)
        self.assertIn("Do not spawn", command)
        self.assertIn("Threat model", skill)
        self.assertIn("Validate skeptically", skill)
        self.assertIn("Analyze attack path", skill)
        self.assertIn("exactly three discovery lenses", skill)
        self.assertIn("SEC-001", skill)
        self.assertIn("Do not fix findings", skill)
        self.assertIn("devo_security_report", command)
        self.assertIn("Remediation plan", skill)
        self.assertIn("language guide routing", skill)
        self.assertIn("research-current-docs", command)
        guides = (ROOT / ".opencode/skills/security/references/language-guides.md").read_text()
        self.assertIn("OpenSSF Secure Coding Guide for Python", guides)
        self.assertIn("A violated checklist rule is not itself a finding", guides)

    def test_security_report_tool_preserves_policy_and_updates_audit_by_identity(self):
        with tempfile.TemporaryDirectory() as tmp:
            security = Path(tmp, "SECURITY.md")
            security.write_text("# Security Policy\n\nReport vulnerabilities privately.\n")
            report = """## Scope
backend/auth
## Guidance evidence
Python 3.12; OpenSSF Python guide; retrieved 2026-08-13.
## Threat model
Remote unauthenticated attacker.
## Validated findings
### SEC-001 Authorization bypass
Evidence and failure path are recorded here.
## Rejected candidates
One candidate rejected because its guard is effective.
## Remediation plan
SEC-001: P0; add authorization guard; verify with an unauthorized request test.
## Limitations
Deployment configuration was unavailable.
"""
            script = f"""
import plugin from './src/index.js';
const hooks = await plugin({{ directory: {json.dumps(tmp)} }});
const tool = hooks.tool.devo_security_report;
await tool.execute({{ audit_id: 'SEC-AUDIT-AUTH', report: {json.dumps(report)} }}, {{ directory: {json.dumps(tmp)} }});
await tool.execute({{ audit_id: 'SEC-AUDIT-AUTH', report: {json.dumps(report.replace('P0', 'P1'))} }}, {{ directory: {json.dumps(tmp)} }});
console.log('done');
"""
            proc = subprocess.run(["node", "--input-type=module", "--eval", script], cwd=ROOT, text=True, capture_output=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            content = security.read_text()
            self.assertIn("Report vulnerabilities privately.", content)
            self.assertEqual(content.count("devo-security-audit:SEC-AUDIT-AUTH:begin"), 1)
            self.assertIn("SEC-001: P1", content)
            self.assertNotIn("SEC-001: P0", content)

    def test_bootstrap_assigns_nested_skill_references_unique_content_identities(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            installed = self.run_bootstrap(project)
            self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
            receipt = json.loads((project / ".opencode/local-engineering-install.json").read_text())
            identities = [item["asset_id"] for item in receipt["assets"]]
            self.assertEqual(len(identities), len(set(identities)))
            self.assertIn("skill.security.references.language-guides", identities)
            self.assertTrue((project / ".opencode/skills/security/references/language-guides.md").is_file())

    def test_bootstrap_conflict_is_transactional_and_force_is_scoped(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            conflict = project / ".opencode/agents/coordinator.md"
            conflict.parent.mkdir(parents=True)
            conflict.write_text("custom coordinator\n")
            blocked = self.run_bootstrap(project)
            self.assertEqual(blocked.returncode, 2)
            self.assertEqual(conflict.read_text(), "custom coordinator\n")
            self.assertFalse((project / "opencode.json").exists())
            forced = self.run_bootstrap(project, "--force")
            self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
            self.assertEqual(conflict.read_text(), (ROOT / ".opencode/agents/coordinator.md").read_text())

    def test_bootstrap_detects_local_change_by_installed_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            installed = self.run_bootstrap(project)
            self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
            target = project / ".opencode/skills/security/SKILL.md"
            target.write_text(target.read_text() + "\nlocal policy\n")
            rerun = self.run_bootstrap(project)
            self.assertEqual(rerun.returncode, 2)
            report = json.loads(rerun.stdout)
            conflict = next(item for item in report["assets"] if item["asset_id"] == "skill.security")
            self.assertEqual(conflict["action"], "conflict")

    def test_bootstrap_retires_only_unchanged_obsolete_managed_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "project"
            project.mkdir()
            self.assertEqual(self.run_bootstrap(project).returncode, 0)
            receipt_path = project / ".opencode/local-engineering-install.json"
            receipt = json.loads(receipt_path.read_text())
            old = project / ".opencode/commands/debug.md"
            old.write_text("managed old debug\n")
            import hashlib
            old_hash = hashlib.sha256(old.read_bytes()).hexdigest()
            receipt["assets"].append({"asset_id": "command.debug", "path": ".opencode/commands/debug.md", "source_sha256": old_hash, "installed_sha256": old_hash})
            receipt_path.write_text(json.dumps(receipt))
            refreshed = self.run_bootstrap(project)
            self.assertEqual(refreshed.returncode, 0, refreshed.stdout + refreshed.stderr)
            self.assertFalse(old.exists())
            retired = json.loads(refreshed.stdout)["retired_assets"]
            self.assertIn({"asset_id": "command.debug", "path": ".opencode/commands/debug.md", "action": "remove"}, retired)

            receipt = json.loads(receipt_path.read_text())
            old.write_text("user-modified old debug\n")
            receipt["assets"].append({"asset_id": "command.debug", "path": ".opencode/commands/debug.md", "source_sha256": old_hash, "installed_sha256": old_hash})
            receipt_path.write_text(json.dumps(receipt))
            preserved = self.run_bootstrap(project)
            self.assertEqual(preserved.returncode, 0, preserved.stdout + preserved.stderr)
            self.assertTrue(old.exists())
            self.assertEqual(json.loads(preserved.stdout)["retired_assets"][0]["action"], "preserve-modified")


if __name__ == "__main__":
    unittest.main()
