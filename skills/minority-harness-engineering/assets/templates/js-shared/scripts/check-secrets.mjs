import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";

const root = fileURLToPath(new URL("..", import.meta.url));
const skip = new Set([".git", "node_modules", "dist", ".next", "out", ".venv", "__pycache__"]);
const patterns = [
  [/AKIA[0-9A-Z]{16}/, "AWS access key"],
  [/-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----/, "private key"],
  [/api[_-]?key\s*[:=]\s*['"][A-Za-z0-9_-]{16,}['"]/i, "hardcoded api key"],
  [/secret\s*[:=]\s*['"][A-Za-z0-9_-]{16,}['"]/i, "hardcoded secret"],
];

function walk(directory) {
  const entries = [];
  for (const name of readdirSync(directory)) {
    if (skip.has(name)) continue;
    const path = join(directory, name);
    if (statSync(path).isDirectory()) {
      entries.push(...walk(path));
    } else if (/\.(ts|tsx|js|jsx|mjs|json|ya?ml|toml|env|sh)$/.test(name) || name === ".env") {
      entries.push(path);
    }
  }
  return entries;
}

let failed = false;
for (const file of walk(root)) {
  const lines = readFileSync(file, "utf8").split("\n");
  lines.forEach((line, index) => {
    for (const [pattern, label] of patterns) {
      if (pattern.test(line)) {
        failed = true;
        console.error(`${relative(root, file)}:${index + 1}: ${label}`);
      }
    }
  });
}

if (failed) {
  console.error("secret scan failed");
  process.exit(1);
}

console.log("secret scan passed");
