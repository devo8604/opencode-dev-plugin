import { access, readFile, readdir } from "node:fs/promises";
import { join } from "node:path";

async function exists(path) {
  try {
    await access(path);
    return true;
  } catch {
    return false;
  }
}

async function hasFiles(directory, predicate) {
  if (!(await exists(directory))) return false;
  const entries = await readdir(directory, { withFileTypes: true, recursive: true });
  return entries.some((entry) => entry.isFile() && predicate(entry.name));
}

export async function inspectReadiness(directory) {
  const blockers = [];
  const warnings = [];
  const detected = [];

  if (!(await exists(join(directory, ".git")))) warnings.push("no Git repository; diff review, attribution, and rollback evidence are unavailable");

  for (const name of ["package.json", "frontend/package.json"]) {
    const path = join(directory, name);
    if (!(await exists(path))) continue;
    detected.push(name);
    const pkg = JSON.parse(await readFile(path, "utf8"));
    const root = name === "package.json" ? directory : join(directory, "frontend");
    const hasTests = await hasFiles(join(root, "src"), (file) => /(?:test|spec)\.[cm]?[jt]sx?$/.test(file));
    const hasTypeScript = await hasFiles(join(root, "src"), (file) => /\.tsx?$/.test(file));
    if (hasTests && !pkg.scripts?.test) blockers.push(`${name} has test files but no test script`);
    if (hasTypeScript && !(await exists(join(root, "tsconfig.json")))) blockers.push(`${name} has TypeScript sources but no tsconfig.json`);
    if (pkg.scripts?.build) detected.push(`${name}:build=${pkg.scripts.build}`);
    if (pkg.scripts?.test) detected.push(`${name}:test=${pkg.scripts.test}`);
  }

  for (const name of ["requirements.txt", "backend/requirements.txt", "pyproject.toml"]) {
    if (await exists(join(directory, name))) detected.push(name);
  }
  if (await exists(join(directory, "docker-compose.yml")) || await exists(join(directory, "compose.yaml"))) {
    detected.push("docker-compose");
    warnings.push("containerized dependencies may be stale after manifest changes; rebuild before accepting verification");
  }

  return { ready: blockers.length === 0, blockers, warnings, detected };
}
