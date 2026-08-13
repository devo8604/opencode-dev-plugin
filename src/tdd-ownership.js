const TEST_PATTERNS = [
  /(^|\/)(tests?|spec|specs|__tests__)(\/|$)/i,
  /(^|\/)(test_[^/]+|[^/]+[._-](test|spec))\.(py|js|jsx|ts|tsx|java|kt|go|rs|rb|php|cs|cpp|c|swift)$/i,
  /(^|\/)conftest\.py$/i,
];

export function isCodeTestPath(value) {
  const path = String(value).replaceAll("\\", "/");
  if (/\.(md|mdx|rst|txt|adoc)$/i.test(path)) return false;
  return TEST_PATTERNS.some((pattern) => pattern.test(path));
}

function editPaths(tool, args) {
  const direct = [args?.filePath, args?.filepath, args?.path, args?.file].filter((value) => typeof value === "string");
  if (direct.length) return direct;
  if (/patch/i.test(tool) && typeof args?.patchText === "string") {
    return [...args.patchText.matchAll(/^\*\*\* (?:Add|Update|Delete) File: (.+)$/gm)].map((match) => match[1].trim());
  }
  if (/patch/i.test(tool) && typeof args?.patch === "string") {
    return [...args.patch.matchAll(/^\*\*\* (?:Add|Update|Delete) File: (.+)$/gm)].map((match) => match[1].trim());
  }
  return [];
}

export function enforceTddOwnership(agent, tool, args) {
  if (!["tdd-tester", "tdd-coder"].includes(agent)) return;
  if (!/(edit|write|patch)/i.test(tool)) return;
  const paths = editPaths(tool, args);
  if (!paths.length) throw new Error(`${agent} may not use ${tool} without a verifiable target path.`);
  const invalid = paths.filter((path) => agent === "tdd-tester" ? !isCodeTestPath(path) : isCodeTestPath(path));
  if (invalid.length) {
    const boundary = agent === "tdd-tester" ? "code-test files only" : "production files only";
    throw new Error(`${agent} ownership violation: ${boundary}; rejected ${invalid.join(", ")}`);
  }
}
