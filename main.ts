// main.ts — news-image-20261127 entry program (Node 22, standard library only).
// Copies the entry image (entry.png, in this repository's root) to the output
// directory the harness names, so the judge sees exactly the bytes we drew.
import { copyFileSync, mkdirSync, existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

function resolveOutputPath(): string {
  if (process.env.MAKEFUN_OUTPUT_DIR) return process.env.MAKEFUN_OUTPUT_DIR;
  if (process.env.OUTPUT_PATH) return process.env.OUTPUT_PATH;
  if (process.env.MAKEFUN_BOT_DIR) return "/output";
  return join(dirname(fileURLToPath(import.meta.url)), "out");
}

const root = dirname(fileURLToPath(import.meta.url));
const src = join(root, "entry.png");
if (!existsSync(src)) {
  throw new Error(`entry.png not found beside main.ts (${src})`);
}
const outDir = resolveOutputPath();
mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, "entry.png"));
