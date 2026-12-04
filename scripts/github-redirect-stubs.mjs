// Builds gh-redirect/: the site that ckalitin.github.io serves now that the blog lives at https://ckalitin.com.
// Every page that exists in dist/ gets a stub that forwards to the same path on ckalitin.com (meta refresh +
// canonical + JS), and 404.html forwards ANY other path the same way, so old and future links keep working.
// Runs as part of `npm run build`, but only acts on GitHub Actions (GITHUB_ACTIONS=true): there it replaces dist/
// with the stubs, so the unchanged deploy.yml publishes them to GitHub Pages. Anywhere else (the Cloudflare build on
// the home server, local builds) it does nothing.
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const DIST = path.join(ROOT, 'dist');
if (process.env.GITHUB_ACTIONS !== 'true' && !process.argv.includes('--force')) process.exit(0);
const OUT = path.join(ROOT, 'gh-redirect');
const BASE = 'https://ckalitin.com';

const stub = (target) => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="refresh" content="0; url=${target}">
<link rel="canonical" href="${target}">
<meta name="robots" content="noindex">
<title>Moved to ckalitin.com</title>
<script>location.replace(${JSON.stringify(target)} + location.search + location.hash);</script>
</head>
<body>
<p>This page has moved to <a href="${target}">${target}</a>.</p>
</body>
</html>
`;

const catchAll = `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<title>Moved to ckalitin.com</title>
<script>location.replace(${JSON.stringify(BASE)} + location.pathname + location.search + location.hash);</script>
<noscript><meta http-equiv="refresh" content="0; url=${BASE}/"></noscript>
</head>
<body>
<p>This site has moved to <a href="${BASE}/">ckalitin.com</a>.</p>
</body>
</html>
`;

fs.rmSync(OUT, { recursive: true, force: true });
let n = 0;
(function walk(dir) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    const p = path.join(dir, e.name);
    if (e.isDirectory()) { walk(p); continue; }
    if (!e.name.endsWith('.html') || p === path.join(DIST, '404.html')) continue;
    const rel = path.relative(DIST, p).split(path.sep).join('/');
    const urlPath = '/' + (rel.endsWith('index.html') ? rel.slice(0, -'index.html'.length) : rel);
    const out = path.join(OUT, rel);
    fs.mkdirSync(path.dirname(out), { recursive: true });
    fs.writeFileSync(out, stub(BASE + urlPath));
    n++;
  }
})(DIST);
fs.writeFileSync(path.join(OUT, '404.html'), catchAll);
fs.writeFileSync(path.join(OUT, '.nojekyll'), '');
if (!process.argv.includes('--keep-dist')) { fs.rmSync(DIST, { recursive: true, force: true }); fs.renameSync(OUT, DIST); }
console.log(`github redirect site: ${n} page stubs + 404 catch-all -> ${BASE}`);
