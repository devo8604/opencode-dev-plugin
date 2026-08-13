import { readFileSync, readdirSync } from "node:fs";
import { realpath, stat } from "node:fs/promises";
import { execFile } from "node:child_process";
import { dirname, join } from "node:path";
import { isAbsolute, relative, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";
import { tool } from "@opencode-ai/plugin";
import { enforceTddOwnership } from "./tdd-ownership.js";

const ROOT = dirname(dirname(fileURLToPath(import.meta.url)));
const SESSION_AGENTS = new Map();
const execFileAsync = promisify(execFile);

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
  const prompt = body(join(ROOT, ".opencode", "commands", `${name}.md`));
  if (name !== "devo-bootstrap") return prompt;
  const script = join(ROOT, "scripts", "bootstrap.py");
  return `${prompt}\n\nToolkit bootstrap script: ${script}\nAlways run a dry-run first. If it has no conflicts, run the same command without --dry-run. The project being bootstrapped is the current OpenCode project unless the user supplies another path.`;
}

const AGENTS = {
  coordinator: {
    description: "Default local-model coding agent for small verified steps with minimal context.",
    mode: "primary",
    maxSteps: 40,
    prompt: body(join(ROOT, ".opencode", "agents", "coordinator.md")),
    permission: {
      todowrite: "allow",
      extract_document: "allow",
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
    permission: { todowrite: "deny", edit: "deny", task: "deny", bash: { "*": "deny", "git diff*": "allow", "git status*": "allow" }, webfetch: "deny", external_directory: "deny" },
  },
  worker: {
    description: "Optional bounded worker for one independent investigation or implementation unit.",
    mode: "subagent",
    maxSteps: 20,
    prompt: body(join(ROOT, ".opencode", "agents", "worker.md")),
    permission: { todowrite: "deny", task: "deny", webfetch: "deny", external_directory: "deny" },
  },
  "tdd-tester": {
    description: "TDD test author restricted to code-test files and focused RED evidence.",
    mode: "subagent",
    maxSteps: 16,
    prompt: body(join(ROOT, ".opencode", "agents", "tdd-tester.md")),
    permission: { todowrite: "deny", task: "deny", bash: "deny", edit: "allow", webfetch: "deny", external_directory: "deny" },
  },
  "tdd-coder": {
    description: "TDD production coder restricted from test files and tasked with the minimum GREEN change.",
    mode: "subagent",
    maxSteps: 16,
    prompt: body(join(ROOT, ".opencode", "agents", "tdd-coder.md")),
    permission: { todowrite: "deny", task: "deny", bash: "deny", edit: "allow", webfetch: "deny", external_directory: "deny" },
  },
};

const COMMAND_DESCRIPTIONS = {
  "devo-bootstrap": "Safely bootstrap the local engineering workflow into the current project.",
  "devo-plugin-help": "Show a practical overview of the local engineering plugin and how to use it.",
  "devo-debug": "Diagnose failing tests or unclear behavior before changing code.",
  "devo-fix": "Fix a localized bug with targeted verification.",
  "devo-govcloud": "Implement or review AWS GovCloud work with partition checks.",
  "devo-implement": "Implement a feature in bounded verified steps.",
  "devo-plan": "Inspect the project and create bounded native todos without implementing.",
  "devo-review": "Review a change from a narrow fresh-context evidence bundle.",
  "devo-security": "Review scoped code for concrete security failure paths.",
  "devo-tdd": "Implement one code behavior with enforced tester/coder ownership and RED-GREEN-RECHECK.",
};

const LocalEngineeringPlugin = async () => ({
  tool: { extract_document: extractDocumentTool },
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
  "tool.execute.before": async (input, output) => {
    enforceTddOwnership(SESSION_AGENTS.get(input.sessionID), input.tool, output.args);
  },
});

export default LocalEngineeringPlugin;
