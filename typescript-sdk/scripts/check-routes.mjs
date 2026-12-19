// Fails if any SDK call targets a path/method the escrow server does not register.
import { readFileSync, existsSync, readdirSync } from 'node:fs';
const srvPath = '../../services/escrow/src/server.ts';
if (!existsSync(srvPath)) { console.log('check-routes: escrow source not present, skipping'); process.exit(0); }
// (1.8.0) routes mounted from lib/*-routes.ts (e.g. growth-routes.ts) count too
const libDir = '../../services/escrow/src/lib/';
const srv = [srvPath, ...readdirSync(libDir).filter((f) => /-routes\.ts$/.test(f)).map((f) => libDir + f)].map((f) => readFileSync(f, 'utf8')).join('\n');
const routes = [...srv.matchAll(/app\.(get|post|put|patch|delete)\(\s*'([^']+)'/g)].map(m => [m[1].toUpperCase(), m[2]]);
const toRe = rp => new RegExp('^' + rp.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/:[A-Za-z_]+/g, '[^/]+') + '$');
let dead = 0, n = 0;
for (const f of readdirSync('src').filter(f => f.endsWith('.ts') && !f.endsWith('.test.ts'))) {
  const src = readFileSync('src/' + f, 'utf8');
  for (const m of src.matchAll(/request\('(GET|POST|PUT|PATCH|DELETE)',\s*(?:'([^']+)'|`([^`]+)`)/g)) {
    const path = (m[2] || m[3].replace(/\$\{([^}]+)\}/g, (_, e) => /\?/.test(e) ? '' : 'X')).split('?')[0];
    if (!path.startsWith('/v1/')) continue;
    n++;
    if (!routes.some(([mm, rp]) => mm === m[1] && toRe(rp).test(path))) { dead++; console.error(`DEAD  ${f}  ${m[1]} ${path}`); }
  }
}
console.log(`check-routes: ${n} SDK calls checked, ${dead} dead`); process.exit(dead ? 1 : 0);
