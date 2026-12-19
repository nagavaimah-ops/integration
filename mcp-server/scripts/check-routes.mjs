// Fails if any MCP tool calls a path/method the escrow server does not register.
// Run from packages/mcp-server. Reads ../../services/escrow/src/server.ts (monorepo).
import { readFileSync, existsSync, readdirSync } from 'node:fs';
const srvPath = '../../services/escrow/src/server.ts';
if (!existsSync(srvPath)) { console.log('check-routes: escrow source not present, skipping'); process.exit(0); }
const mcp = readFileSync('src/server.ts', 'utf8');
// (2.3.0) routes mounted from lib/*-routes.ts (e.g. growth-routes.ts) count too
const libDir = '../../services/escrow/src/lib/';
const srv = [srvPath, ...readdirSync(libDir).filter((f) => /-routes\.ts$/.test(f)).map((f) => libDir + f)].map((f) => readFileSync(f, 'utf8')).join('\n');
const routes = [...srv.matchAll(/app\.(get|post|put|patch|delete)\(\s*'([^']+)'/g)].map(m => [m[1].toUpperCase(), m[2]]);
const toRe = rp => new RegExp('^' + rp.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/:[A-Za-z_]+/g, '[^/]+') + '$');
const tools = [...mcp.matchAll(/server\.tool\(\s*'([a-z_0-9]+)'[\s\S]*?call\('(GET|POST|PUT|PATCH|DELETE)',\s*(?:'([^']+)'|`([^`]+)`)/g)];
let dead = 0;
for (const [, name, method, p1, p2] of tools) {
  const path = (p1 || p2.replace(/\$\{([^}]+)\}/g, (_, e) => /\?/.test(e) ? '' : 'X')).split('?')[0];
  const ok = routes.some(([m, rp]) => m === method && toRe(rp).test(path));
  if (!ok) { dead++; console.error(`DEAD  ${name.padEnd(24)} ${method} ${path}`); }
}
console.log(`check-routes: ${tools.length} tool calls checked, ${dead} dead`);
process.exit(dead ? 1 : 0);
