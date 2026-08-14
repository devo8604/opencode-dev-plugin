import { readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";

const MARKER = "<!-- devo-plan-schema: 1 -->";
const ITEM = /^- \[([ xX])\] \[([A-Za-z0-9][A-Za-z0-9._-]*)\] (.+)$/;
const FIELD = /^\s+(?:-\s+)?(Acceptance|Verification|Delivery|Evidence|Blocked):\s*(.*)$/i;
const FORMAT_EXAMPLE = `Updated: YYYY-MM-DD
Status: active

### M1 — Milestone
- [ ] [M1-01] Bounded outcome
  - Acceptance: Observable result.
  - Verification: Exact test or check.
  - Delivery: TDD
  - Evidence: Not run.
  - Blocked: No.

## Current state

Completed: None.
Next: [M1-01] Bounded outcome.
Blocked: None.
Risks: None.`;

function normalizeDelivery(value) {
  const normalized = value.trim().toLowerCase();
  if (normalized === "tdd") return "TDD";
  if (new Set(["direct", "manual", "non-tdd", "non_tdd"]).has(normalized)) return "direct";
  return value.trim();
}

export function parsePlan(text) {
  const result = { valid: false, schema: 1, plan_id: null, updated: null, status: null, milestone: null, items: [], errors: [] };
  if (!text.includes(MARKER)) result.errors.push("missing Devo plan schema marker");
  const id = text.match(/^Plan ID:\s*(\S.*?)\s*$/m)?.[1];
  if (!id) result.errors.push("missing Plan ID");
  result.plan_id = id ?? null;
  result.updated = text.match(/^Updated:\s*(\S.*?)\s*$/m)?.[1] ?? null;
  result.status = text.match(/^Status:\s*(\S.*?)\s*$/m)?.[1] ?? null;
  if (!result.updated) result.errors.push("missing Updated");
  if (!result.status) result.errors.push("missing Status");
  if (!text.includes("## Current state")) result.errors.push("missing Current state section");
  if (!/^Completed:\s*.*$/m.test(text)) result.errors.push("missing canonical Completed state");
  if (!/^Next:\s*.*$/m.test(text)) result.errors.push("missing canonical Next state");

  let currentMilestone = null;
  let activeMilestone = null;
  let currentItem = null;
  const ids = new Set();
  for (const line of text.split(/\r?\n/)) {
    const heading = line.match(/^###\s+(.+)$/);
    if (heading) {
      currentMilestone = heading[1].trim();
      currentItem = null;
      continue;
    }
    const item = line.match(ITEM);
    if (item) {
      const entry = {
        id: item[2],
        title: item[3].trim(),
        status: item[1].trim() ? "completed" : "pending",
        priority: "medium",
        milestone: currentMilestone,
        acceptance: "",
        verification: "",
        delivery: "direct",
        evidence: "Not run.",
        blocked: "",
      };
      if (ids.has(entry.id)) result.errors.push(`duplicate item ID: ${entry.id}`);
      ids.add(entry.id);
      result.items.push(entry);
      currentItem = entry;
      if (!activeMilestone && entry.status !== "completed") activeMilestone = currentMilestone;
      continue;
    }
    const field = line.match(FIELD);
    if (field && currentItem) {
      const name = field[1].toLowerCase();
      currentItem[name] = name === "delivery" ? normalizeDelivery(field[2]) : field[2].trim();
    }
  }
  result.milestone = activeMilestone;
  const current = result.items.filter((item) => item.milestone === activeMilestone && item.status !== "completed");
  result.todos = current.map((item, index) => ({
    content: `[${item.id}] ${item.title} | Verify: ${item.verification || "verification missing"}`,
    status: "pending",
    priority: index === 0 ? "high" : item.priority,
  }));
  if (!result.items.length) result.errors.push("no structured plan items; expected '- [ ] [M1-01] Title'");
  for (const item of result.items) {
    if (!item.milestone) result.errors.push(`item ${item.id} is outside a milestone`);
    if (!item.acceptance) result.errors.push(`item ${item.id} lacks Acceptance`);
    if (!item.verification) result.errors.push(`item ${item.id} lacks Verification`);
    if (!new Set(["TDD", "direct"]).has(item.delivery)) result.errors.push(`item ${item.id} Delivery must be TDD or direct`);
  }
  result.valid = result.errors.length === 0;
  if (!result.valid) result.format_example = FORMAT_EXAMPLE;
  return result;
}

export async function readPlanState(directory) {
  const path = join(directory, "PLAN.md");
  try {
    const text = await readFile(path, "utf8");
    return { path, exists: true, ...parsePlan(text) };
  } catch (error) {
    if (error?.code === "ENOENT") return { path, exists: false, valid: false, errors: ["PLAN.md does not exist"], format_example: FORMAT_EXAMPLE, items: [], todos: [] };
    throw error;
  }
}

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

export async function completePlanItem(directory, itemId, evidence) {
  const state = await readPlanState(directory);
  if (!state.valid) throw new Error(`Cannot advance invalid PLAN.md: ${state.errors.join("; ")}`);
  const item = state.items.find((candidate) => candidate.id === itemId);
  if (!item) throw new Error(`Unknown plan item ID: ${itemId}`);
  if (item.status === "completed") throw new Error(`Plan item ${itemId} is already completed`);
  const compactEvidence = evidence.replace(/\s+/g, " ").trim();
  if (!compactEvidence) throw new Error("Verification evidence is required");

  const path = join(directory, "PLAN.md");
  let text = await readFile(path, "utf8");
  const escapedId = escapeRegExp(itemId);
  const itemLine = new RegExp(`^- \\[ \\] \\[${escapedId}\\] `, "m");
  if (!itemLine.test(text)) throw new Error(`Pending item line for ${itemId} was not found`);
  text = text.replace(itemLine, `- [x] [${itemId}] `);

  const lines = text.split(/\r?\n/);
  const start = lines.findIndex((line) => new RegExp(`^- \\[x\\] \\[${escapedId}\\] `, "i").test(line));
  let end = lines.length;
  for (let index = start + 1; index < lines.length; index += 1) {
    if (/^(?:- \[[ xX]\] \[|###?\s+)/.test(lines[index])) {
      end = index;
      break;
    }
  }
  const relativeEvidenceIndex = lines.slice(start + 1, end).findIndex((line) => /^\s+(?:-\s+)?Evidence:\s*/i.test(line));
  if (relativeEvidenceIndex < 0) throw new Error(`Plan item ${itemId} has no Evidence field`);
  const evidenceIndex = start + 1 + relativeEvidenceIndex;
  const prefix = lines[evidenceIndex].match(/^(\s+(?:-\s+)?Evidence:\s*)/i)?.[1] ?? "  - Evidence: ";
  lines[evidenceIndex] = `${prefix}${compactEvidence}`;
  text = lines.join("\n");
  text = text.replace(/^Updated:\s*.*$/m, `Updated: ${new Date().toISOString().slice(0, 10)}`);

  const preview = parsePlan(text);
  if (!preview.valid) throw new Error(`Completion would make PLAN.md invalid: ${preview.errors.join("; ")}`);
  const completed = preview.items.filter((candidate) => candidate.status === "completed").map((candidate) => candidate.id);
  const next = preview.items.find((candidate) => candidate.status !== "completed");
  text = text.replace(/^Completed:\s*.*$/m, `Completed: ${completed.join(", ") || "None"}.`);
  text = text.replace(/^Next:\s*.*$/m, `Next: ${next ? `[${next.id}] ${next.title}` : "None"}.`);
  if (!next) text = text.replace(/^Status:\s*.*$/m, "Status: complete");
  await writeFile(path, text, "utf8");
  return readPlanState(directory);
}

export function commandPlanContext(state) {
  const compact = {
    exists: state.exists,
    valid: state.valid,
    schema: state.schema,
    plan_id: state.plan_id,
    updated: state.updated,
    status: state.status,
    current_milestone: state.milestone,
    completed_count: state.items?.filter((item) => item.status === "completed").length ?? 0,
    total_count: state.items?.length ?? 0,
    todos: state.todos ?? [],
    errors: state.errors ?? [],
    format_example: state.valid ? undefined : state.format_example,
  };
  return [
    "DEVO PLAN STATE (plugin-generated; authoritative for this command)",
    JSON.stringify(compact, null, 2),
    state.valid
      ? "MUST call todowrite exactly once with the `todos` array above before other workflow actions. Replace this session's entire native todo list; never merge old session todos. PLAN.md remains authoritative."
      : "PLAN state is invalid. Do not infer state from native todos. For devo-plan, make one repair attempt using format_example, validate once more, then stop and report remaining errors. For other commands, stop and report the validation errors and format_example. Do not repeat an unchanged repair.",
  ].join("\n");
}
