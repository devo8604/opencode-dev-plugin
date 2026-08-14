import { readFileSync, readdirSync } from "node:fs";
import { readFile, realpath, stat, writeFile } from "node:fs/promises";
import { execFile } from "node:child_process";
import { randomUUID } from "node:crypto";
import { dirname, join } from "node:path";
import { isAbsolute, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import { tool } from "@opencode-ai/plugin";
import { enforceTddOwnership } from "./tdd-ownership.js";
import { commandPlanContext, completePlanItem, readPlanState } from "./plan-state.js";
import { inspectReadiness } from "./readiness.js";

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)));
const SESSION_AGENTS = new Map();
const VERIFICATIONS = new Map();
const execFileAsync = promisify(execFile);

const planStateTool = tool({
  description: "Read and validate the project PLAN.md, returning stable item IDs and the exact canonical native-todo payload for the current milestone. PLAN.md is authoritative; never merge older session todos.",
  args: {},
  async execute(_args, context) {
    const state = await readPlanState(context.directory);
    return { title: state.valid ? `Plan ${state.plan_id}` : "Invalid Devo plan", output: JSON.stringify(state, null, 2), metadata: { valid: state.valid, plan_id: state.plan_id } };
  },
});

const planCompleteTool = tool({
  description: "Mark one PLAN.md item complete using a one-use successful verification ID issued by devo_verify in the same session and project.",
  args: {
    item_id: tool.schema.string().describe("Stable plan item ID, for example M2-01"),
    verification_id: tool.schema.string().uuid().describe("One-use ID returned by a successful devo_verify call"),
  },
  async execute(args, context) {
    const proof = VERIFICATIONS.get(args.verification_id);
    if (!proof) throw new Error("Unknown, failed, expired, or already-used verification ID");
    if (proof.session_id !== context.sessionID || proof.directory !== resolve(context.directory)) throw new Error("Verification ID belongs to another session or project");
    VERIFICATIONS.delete(args.verification_id);
    const evidence = `${proof.command} -> exit 0; ${proof.summary} (${proof.verified_at})`;
    const state = await completePlanItem(context.directory, args.item_id, evidence);
    return { title: `Completed ${args.item_id}`, output: JSON.stringify(state, null, 2), metadata: { valid: state.valid, plan_id: state.plan_id, item_id: args.item_id } };
  },
});

const verifyTool = tool({
  description: "Run the exact project verification command and issue a one-use completion ID only when it exits successfully. Failed checks never produce completion evidence.",
  args: {
    command: tool.schema.string().min(1).describe("Exact non-interactive test, build, lint, or validation command"),
    cwd: tool.schema.string().default(".").describe("Project-relative working directory"),
    timeout_seconds: tool.schema.number().int().min(1).max(900).default(300),
  },
  async execute(args, context) {
    const project = resolve(context.directory);
    const cwd = resolve(project, args.cwd);
    const outside = relative(project, cwd).startsWith("..") || isAbsolute(relative(project, cwd));
    if (outside) throw new Error("Verification working directory must remain inside the project");
    try {
      const { stdout, stderr } = await execFileAsync("/bin/sh", ["-lc", args.command], {
        cwd,
        timeout: args.timeout_seconds * 1000,
        maxBuffer: 4_000_000,
        signal: context.abort,
      });
      const combined = `${stdout}${stderr}`.trim();
      const summary = combined.slice(-2000) || "command completed without output";
      const verificationId = randomUUID();
      VERIFICATIONS.set(verificationId, {
        session_id: context.sessionID,
        directory: project,
        command: args.command,
        summary: summary.replace(/\s+/g, " "),
        verified_at: new Date().toISOString(),
      });
      return { title: "Verification passed", output: JSON.stringify({ passed: true, exit_code: 0, verification_id: verificationId, command: args.command, output: combined }, null, 2), metadata: { passed: true, exit_code: 0, verification_id: verificationId } };
    } catch (error) {
      const combined = `${error?.stdout ?? ""}${error?.stderr ?? ""}`.trim();
      return { title: "Verification failed", output: JSON.stringify({ passed: false, exit_code: Number.isInteger(error?.code) ? error.code : null, command: args.command, output: combined, error: error?.message }, null, 2), metadata: { passed: false, exit_code: error?.code ?? null } };
    }
  },
});

const readinessTool = tool({
  description: "Inspect project verification readiness before implementation: VCS availability, missing test scripts/configuration, manifests, and container dependency drift risk.",
  args: {},
  async execute(_args, context) {
    const result = await inspectReadiness(context.directory);
    return { title: result.ready ? "Project readiness passed" : "Project readiness blocked", output: JSON.stringify(result, null, 2), metadata: { ready: result.ready } };
  },
});

const securityReportTool = tool({
  description: "Persist one completed Devo security audit and remediation plan in root SECURITY.md while preserving policy and user-authored content outside that audit's identity markers.",
  args: {
    audit_id: tool.schema.string().regex(/^[A-Za-z0-9][A-Za-z0-9._-]*$/).describe("Stable audit identity, for example SEC-AUDIT-2026-08-13-AUTH"),
    report: tool.schema.string().min(200).describe("Markdown containing Scope, Guidance evidence, Threat model, Validated findings, Rejected candidates, Remediation plan, Implementation handoff, and Limitations headings"),
  },
  async execute(args, context) {
    const required = ["Scope", "Guidance evidence", "Threat model", "Validated findings", "Rejected candidates", "Remediation plan", "Implementation handoff", "Limitations"];
    const missing = required.filter((heading) => !new RegExp(`^#{2,4}\\s+${heading}\\s*$`, "im").test(args.report));
    if (missing.length) throw new Error(`Security report lacks required headings: ${missing.join(", ")}`);
    const findings = args.report.match(/^##\s+Validated findings\s*$([\s\S]*?)^##\s+/im)?.[1] ?? "";
    const handoff = args.report.match(/^##\s+Implementation handoff\s*$([\s\S]*?)^##\s+/im)?.[1] ?? "";
    const findingIds = [...new Set(findings.match(/\bSEC-\d{3,}\b/g) ?? [])];
    const handoffIds = new Set(handoff.match(/\bSEC-\d{3,}\b/g) ?? []);
    const unmapped = findingIds.filter((id) => !handoffIds.has(id));
    if (unmapped.length) throw new Error(`Validated findings lack implementation handoff entries: ${unmapped.join(", ")}`);
    if (findingIds.length === 0 && !/^\s*None[.\s]*$/i.test(handoff)) throw new Error("Implementation handoff must be None when no validated findings exist");
    if (/status\s*:\s*resolved/i.test(handoff) && !/Verification evidence\s*:/i.test(handoff)) throw new Error("Resolved security handoff requires Verification evidence");
    const path = join(context.directory, "SECURITY.md");
    let existing;
    try {
      existing = await readFile(path, "utf8");
    } catch (error) {
      if (error?.code !== "ENOENT") throw error;
      existing = "# Security\n";
    }
    const begin = `<!-- devo-security-audit:${args.audit_id}:begin -->`;
    const end = `<!-- devo-security-audit:${args.audit_id}:end -->`;
    const section = `${begin}\n${args.report.trim()}\n${end}`;
    const escapedId = args.audit_id.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
    const prior = new RegExp(`<!-- devo-security-audit:${escapedId}:begin -->[\\s\\S]*?<!-- devo-security-audit:${escapedId}:end -->`, "m");
    const updated = prior.test(existing) ? existing.replace(prior, section) : `${existing.trimEnd()}\n\n${section}\n`;
    await writeFile(path, updated, "utf8");
    return { title: `Wrote security audit ${args.audit_id}`, output: JSON.stringify({ path, audit_id: args.audit_id, updated_existing_audit: prior.test(existing) }, null, 2), metadata: { path, audit_id: args.audit_id } };
  },
});

const extractDocumentTool = tool({
  description: "Extract bounded text from DOCX, XLSX, PPTX, ODT/ODS/ODP, PDF, CSV, JSON, XML/HTML, or plain-text files for summarization and analysis. Use this instead of reading binary office files. Output begins with extraction metadata and reports truncation.",
  args: {
    path: tool.schema.string().describe("Project-relative or absolute path to the document"),
    max_chars: tool.schema.number().int().min(1000).max(100000).default(20000).describe("Maximum extracted characters returned to the model"),
  },
  async execute(args, context) {
    const candidate = resolve(context.directory, args.path);
    const actual = await realpath(candidate);
    const project = await realpath(context.directory);
    const outside = relative(project, actual).startsWith("..") || isAbsolute(relative(project, actual));
    if (outside) {
      await context.ask({
        permission: "external_directory",
        patterns: [actual],
        always: [dirname(actual)],
        metadata: { path: actual, operation: "extract document text" },
      });
    }
    if (!(await stat(actual)).isFile()) throw new Error(`Not a regular file: ${actual}`);
    const script = join(ROOT, "scripts", "extract_document.py");
    const { stdout } = await execFileAsync("python3", [script, actual, "--max-chars", String(args.max_chars)], {
      maxBuffer: 2_000_000,
      signal: context.abort,
    });
    return { title: `Extracted ${args.path}`, output: stdout.trim(), metadata: { path: actual } };
  },
});

function body(path) {
  const text = readFileSync(path, "utf8");
  const match = text.match(/^---\r?\n[\s\S]*?\r?\n---\r?\n([\s\S]*)$/);
  if (!match) throw new Error(`Invalid workflow frontmatter: ${path}`);
  return match[1].trim();
}

function commandTemplate(name) {
  return body(join(ROOT, ".opencode", "commands", `${name}.md`));
}

const bootstrapProjectTool = tool({
  description: "Preview or install the Devo workflow into a project using the plugin's own bootstrap script. The active OpenCode project is the default target; no script discovery is needed. Always preview first and install only when the report has no conflicts.",
  args: {
    target: tool.schema.string().default(".").describe("Target project path, relative to the active OpenCode project"),
    action: tool.schema.enum(["preview", "install"]).default("preview"),
    force: tool.schema.boolean().default(false).describe("Replace conflicting managed assets only after explicit approval"),
  },
  async execute(args, context) {
    const candidate = resolve(context.directory, args.target);
    const actual = await realpath(candidate);
    const active = await realpath(context.directory);
    const outside = relative(active, actual).startsWith("..") || isAbsolute(relative(active, actual));
    if (outside) {
      await context.ask({
        permission: "external_directory",
        patterns: [actual],
        always: [actual],
        metadata: { path: actual, operation: "bootstrap Devo workflow" },
      });
    }
    const argv = [join(ROOT, "scripts", "bootstrap.py"), actual];
    if (args.action === "preview") argv.push("--dry-run");
    if (args.force) argv.push("--force");
    try {
      const { stdout } = await execFileAsync("python3", argv, { maxBuffer: 4_000_000, signal: context.abort });
      return { title: `${args.action === "preview" ? "Previewed" : "Bootstrapped"} ${args.target}`, output: stdout.trim(), metadata: { target: actual, action: args.action } };
    } catch (error) {
      if (error?.stdout) return { title: `Bootstrap ${args.action} requires attention`, output: String(error.stdout).trim(), metadata: { target: actual, action: args.action, exit_code: error.code } };
      throw error;
    }
  },
});

const AGENTS = {
  coordinator: {
    description: "Default local-model coding agent for small verified steps with minimal context.",
    mode: "primary",
    maxSteps: 40,
    prompt: body(join(ROOT, ".opencode", "agents", "coordinator.md")),
    permission: {
      todowrite: "allow",
      extract_document: "allow",
      devo_plan_state: "allow",
      devo_plan_complete: "allow",
      devo_verify: "allow",
      devo_project_readiness: "allow",
      devo_security_report: "allow",
      task: { "*": "deny", reviewer: "allow", worker: "ask", "tdd-tester": "allow", "tdd-coder": "allow" },
      webfetch: "ask",
      external_directory: "ask",
    },
  },
  reviewer: {
    description: "Fresh-context read-only review of acceptance criteria, diff, relevant code, and test evidence.",
    mode: "subagent",
    maxSteps: 16,
    prompt: body(join(ROOT, ".opencode", "agents", "reviewer.md")),
    permission: { todowrite: "deny", edit: "deny", task: "deny", devo_verify: "deny", devo_plan_complete: "deny", devo_security_report: "deny", bash: { "*": "deny", "git diff*": "allow", "git status*": "allow" }, webfetch: "deny", external_directory: "deny" },
  },
  worker: {
    description: "Optional bounded worker for one independent investigation or implementation unit.",
    mode: "subagent",
    maxSteps: 20,
    prompt: body(join(ROOT, ".opencode", "agents", "worker.md")),
    permission: { todowrite: "deny", task: "deny", devo_verify: "deny", devo_plan_complete: "deny", devo_security_report: "deny", webfetch: "deny", external_directory: "deny" },
  },
  "tdd-tester": {
    description: "TDD test author restricted to code-test files and focused RED evidence.",
    mode: "subagent",
    maxSteps: 16,
    prompt: body(join(ROOT, ".opencode", "agents", "tdd-tester.md")),
    permission: { todowrite: "deny", task: "deny", bash: "deny", devo_verify: "deny", devo_plan_complete: "deny", devo_security_report: "deny", edit: "allow", webfetch: "deny", external_directory: "deny" },
  },
  "tdd-coder": {
    description: "TDD production coder restricted from test files and tasked with the minimum GREEN change.",
    mode: "subagent",
    maxSteps: 16,
    prompt: body(join(ROOT, ".opencode", "agents", "tdd-coder.md")),
    permission: { todowrite: "deny", task: "deny", bash: "deny", devo_verify: "deny", devo_plan_complete: "deny", devo_security_report: "deny", edit: "allow", webfetch: "deny", external_directory: "deny" },
  },
};

const COMMAND_DESCRIPTIONS = {
  "devo-bootstrap": "Safely bootstrap the local engineering workflow into the current project.",
  "devo-plugin-help": "Show a practical overview of the local engineering plugin and how to use it.",
  "devo-debug": "Diagnose failing tests or unclear behavior before changing code.",
  "devo-govcloud": "Implement or review AWS GovCloud work with partition checks.",
  "devo-implement": "Implement a bug fix, feature, or refactor in bounded verified steps.",
  "devo-plan": "Inspect the project and create bounded native todos without implementing.",
  "devo-review": "Review a change from a narrow fresh-context evidence bundle.",
  "devo-security": "Run a bounded evidence-driven security audit in standard or deep mode.",
  "devo-status": "Validate durable plan state and refresh the current session todo view.",
};

const LocalEngineeringPlugin = async (pluginInput = {}) => ({
  tool: { extract_document: extractDocumentTool, devo_project_readiness: readinessTool, devo_verify: verifyTool, devo_plan_state: planStateTool, devo_plan_complete: planCompleteTool, devo_security_report: securityReportTool, devo_bootstrap_project: bootstrapProjectTool },
  config: async (config) => {
    config.agent ??= {};
    for (const [name, definition] of Object.entries(AGENTS)) config.agent[name] ??= definition;

    config.command ??= {};
    const names = readdirSync(join(ROOT, ".opencode", "commands"), { withFileTypes: true })
      .filter((entry) => entry.isFile() && entry.name.endsWith(".md"))
      .map((entry) => entry.name.slice(0, -3));
    for (const name of names) {
      config.command[name] ??= {
        description: COMMAND_DESCRIPTIONS[name] ?? `Run the ${name} local engineering workflow.`,
        agent: "coordinator",
        subtask: false,
        template: commandTemplate(name),
      };
    }
  },
  "chat.message": async (input) => {
    if (input.agent) SESSION_AGENTS.set(input.sessionID, input.agent);
  },
  "command.execute.before": async (input, output) => {
    if (!input.command.startsWith("devo-")) return;
    if (input.command === "devo-plugin-help" || input.command === "devo-bootstrap") return;
    const state = await readPlanState(pluginInput.directory ?? process.cwd());
    if (input.command === "devo-security" && !state.valid) {
      output.parts.push({
        type: "text",
        text: [
          "DEVO PLAN STATE (plugin-generated)",
          "No valid durable plan is available. The security audit MUST proceed and write SECURITY.md first.",
          "Before automatic remediation, create or repair content-identified PLAN.md with one bounded item per eligible SEC-* finding, then validate it and refresh native todos.",
          `Existing plan errors: ${state.errors.join("; ")}`,
        ].join("\n"),
        synthetic: true,
      });
      return;
    }
    output.parts.push({ type: "text", text: commandPlanContext(state), synthetic: true });
  },
  "tool.execute.before": async (input, output) => {
    enforceTddOwnership(SESSION_AGENTS.get(input.sessionID), input.tool, output.args);
  },
});

export default LocalEngineeringPlugin;
