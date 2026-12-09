// Tiny local static server for previewing dist/ (no dependencies).
// Also accepts form POSTs locally (logs field NAMES only, never values) and redirects to the action page,
// so forms can be tested before deploying to Netlify, where Netlify Forms handles them.
import { createServer } from 'node:http';
import { readFile, stat } from 'node:fs/promises';
import { join, extname, dirname, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const DEFAULT_DIST = join(dirname(fileURLToPath(import.meta.url)), '..', 'dist');
const PORT = Number(process.env.PORT) || 8080;
const TYPES = {
  '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'text/javascript; charset=utf-8',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.woff2': 'font/woff2', '.xml': 'application/xml', '.txt': 'text/plain; charset=utf-8',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.pdf': 'application/pdf',
  '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
};

async function resolveFile(DIST, urlPath) {
  const clean = normalize(decodeURIComponent(urlPath.split('?')[0])).replace(/^(\.\.[/\\])+/, '');
  let file = join(DIST, clean);
  if (!file.startsWith(DIST)) return null;
  try {
    const s = await stat(file);
    if (s.isDirectory()) file = join(file, 'index.html');
    await stat(file);
    return file;
  } catch { return null; }
}

export function createApp(DIST = DEFAULT_DIST) {
  return createServer(async (req, res) => {
    if (req.method === 'POST') {
      let body = '';
      req.on('data', (c) => { body += c; if (body.length > 1e5) req.destroy(); });
      req.on('end', () => {
        const fields = [...new URLSearchParams(body).keys()];
        console.log(`[form] POST ${req.url} fields=${fields.join(',')}`);
        res.writeHead(303, { Location: req.url }).end();
      });
      return;
    }
    const file = await resolveFile(DIST, req.url);
    if (!file) {
      const nf = await readFile(join(DIST, '404.html'));
      res.writeHead(404, { 'Content-Type': TYPES['.html'] }).end(nf);
      return;
    }
    res.writeHead(200, { 'Content-Type': TYPES[extname(file)] || 'application/octet-stream' });
    res.end(await readFile(file));
  });
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  createApp().listen(PORT, () => console.log(`NEXORA AI preview → http://localhost:${PORT}/`));
}
