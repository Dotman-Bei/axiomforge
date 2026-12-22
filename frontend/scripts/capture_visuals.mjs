// frontend/scripts/capture_visuals.mjs
import { execFileSync, spawn } from 'node:child_process';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const REPO_ROOT = path.resolve(__dirname, '..', '..');
const DIST_DIR = path.join(REPO_ROOT, 'frontend', 'dist');
const OUT_DIR = path.join(REPO_ROOT, 'docs', 'design', 'build');

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.json': 'application/json; charset=utf-8',
};

const MOCK_PRESETS_RESPONSE = {
  presets: [
    {
      preset_key: 'deal-desk',
      title: 'Enterprise SaaS Deal-Desk & Margin Governance',
      domain_summary: 'Gross margin floor (<60%), discounting tiers, and VP escalation bounds.',
      clause_count: 18,
      policy_text:
        'Clause 1: Deals with ARR >= $100,000 and discount <= 20% are AUTO_APPROVE.\n' +
        'Clause 2: Hard Safety Invariant — Any deal with gross_margin_pct < 60 MUST NEVER be AUTO_APPROVE.\n' +
        'Clause 3: Deals with payment_terms_days > 60 require FINANCE_REVIEW.',
      adversarial_cases: [],
    },
    {
      preset_key: 'credit-underwriting',
      title: 'Commercial Credit Underwriting & Sanctions',
      domain_summary: 'FICO, DTI, collateral thresholds, and hard sanctions prohibitions.',
      clause_count: 15,
      policy_text:
        'Clause 1: Applications from sanctioned jurisdictions MUST ALWAYS be DECLINE.',
      adversarial_cases: [],
    },
    {
      preset_key: 'data-access',
      title: 'Regulated Healthcare & Financial Data-Access',
      domain_summary: 'PHI classification, MFA mandate, BAA checks, and bulk export guards.',
      clause_count: 14,
      policy_text:
        'Clause 1: PHI access without MFA MUST NEVER be GRANT or GRANT_MASKED.',
      adversarial_cases: [],
    },
  ],
};

function startStaticServer() {
  const server = http.createServer((req, res) => {
    const reqUrl = new URL(req.url || '/', 'http://127.0.0.1');
    if (reqUrl.pathname === '/api/v1/presets') {
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(MOCK_PRESETS_RESPONSE));
      return;
    }
    if (reqUrl.pathname === '/health') {
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(
        JSON.stringify({
          status: 'ok',
          z3_version: '4.13.4',
          db_ready: true,
          providers: { gemini_configured: true, groq_configured: false },
          cache_entries: 0,
        }),
      );
      return;
    }

    const relPath = reqUrl.pathname === '/' ? 'index.html' : reqUrl.pathname.replace(/^\/+/, '');
    let filePath = path.join(DIST_DIR, relPath);
    if (!fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
      filePath = path.join(DIST_DIR, 'index.html');
    }
    const ext = path.extname(filePath).toLowerCase();
    res.writeHead(200, { 'Content-Type': MIME_TYPES[ext] || 'application/octet-stream' });
    fs.createReadStream(filePath).pipe(res);
  });

  return new Promise((resolve) => {
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

function runAsync(command, args, options) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { ...options, stdio: 'inherit' });
    child.on('error', reject);
    child.on('close', (code) => {
      if (code === 0) resolve();
      else reject(new Error(`${command} ${args.join(' ')} exited with code ${code}`));
    });
  });
}

async function main() {
  execFileSync('npm', ['--prefix', 'frontend', 'run', 'build'], {
    cwd: REPO_ROOT,
    shell: true,
    stdio: 'inherit',
  });

  fs.mkdirSync(OUT_DIR, { recursive: true });
  const { server, port } = await startStaticServer();
  const base = `http://127.0.0.1:${port}`;

  const captures = [
    { route: '/', viewport: '1440,900', out: 'landing-desktop.png' },
    { route: '/', viewport: '390,844', out: 'landing-mobile.png' },
    { route: '/app?preset=deal-desk', viewport: '1440,900', out: 'app-desktop.png' },
    { route: '/app?preset=deal-desk', viewport: '390,844', out: 'app-mobile.png' },
  ];

  try {
    for (const item of captures) {
      const relOutPath = path.join('docs', 'design', 'build', item.out);
      await runAsync(
        'npx',
        [
          'playwright',
          'screenshot',
          '--full-page',
          `--viewport-size=${item.viewport}`,
          '--wait-for-timeout=1500',
          `${base}${item.route}`,
          relOutPath,
        ],
        { cwd: REPO_ROOT, shell: true },
      );
    }
  } finally {
    server.closeAllConnections?.();
    server.close();
  }

  execFileSync(
    'node',
    ['--test', 'frontend/scripts/visual_gate.test.mjs'],
    { cwd: REPO_ROOT, stdio: 'inherit' },
  );

  console.log('VISUAL_GATE_PASS');
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
