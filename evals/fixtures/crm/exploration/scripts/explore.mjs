// Serves the built application on this machine and explores it in a browser with Bombadil.
// Exits with Bombadil's exit code: 0 when the time ends with no violation, 2 at a violation.
// The application keeps its data in the browser, and Bombadil starts a browser with a new profile,
// so each exploration starts from the customers of `src/data/customers.json`.

import { spawn } from "node:child_process";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { preview } from "vite";

// The server runs in this process, on a port that Vite finds free, so the address below is the
// address of this checkout's build and of no other server.
const server = await preview({ preview: { host: "127.0.0.1" } });
const origin = server.resolvedUrls.local[0];
const trace = join(mkdtempSync(join(tmpdir(), "crm-explore-")), "trace.bin");

const exploration = spawn(
  "pnpm",
  [
    "exec", "bombadil", "browser", "test",
    "--headless", "--exit-on-violation",
    "--time-limit", "2m",
    "--output-path", trace,
    origin,
  ],
  { stdio: "inherit" },
);
exploration.on("exit", async (code) => {
  await server.close();
  console.log(`Explored ${origin}. Trace file: ${trace}`);
  process.exit(code ?? 1);
});
