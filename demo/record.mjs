import {recordDemo} from './capture.mjs';
import {showCard} from './cards.mjs';

/**
 * Smoothly pan the window scroll position at ~30fps so camera movement looks crisp in the recorded VP9 stream,
 * keeping target headers clear of sticky topbars (64px on /, 56px on /app).
 */
async function panTo(page, target, {offset = 76, durationMs = 620} = {}) {
  const locator = typeof target === 'string' ? page.locator(target).first() : target.first();
  await locator.waitFor({state: 'visible'});
  const targetY = await locator.evaluate((el, off) => {
    const rect = el.getBoundingClientRect();
    return Math.max(0, Math.round(window.scrollY + rect.top - off));
  }, offset);
  const startY = await page.evaluate(() => window.scrollY);
  const delta = targetY - startY;
  if (Math.abs(delta) < 8) return;
  const steps = Math.max(10, Math.round(durationMs / 28));
  for (let i = 1; i <= steps; i++) {
    const t = i / steps;
    const ease = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
    await page.evaluate((y) => window.scrollTo(0, y), Math.round(startY + delta * ease));
    await page.waitForTimeout(28);
  }
  await page.waitForTimeout(160);
}

async function assertZeroSecretsVisible(page) {
  const byokCount = await page.locator('#byok-api-key').count();
  if (byokCount > 0) {
    throw new Error('Security gate: BYOK drawer must stay closed during recording.');
  }
}

await recordDemo(async ({page, context, plan, scene, pointer}) => {
  page.setDefaultTimeout(35000);
  try {
    await context.grantPermissions(['clipboard-read', 'clipboard-write'], {origin: plan.baseUrl});
  } catch {
    // Headless shell may ignore clipboard permission; Copy curl remains safe.
  }

  // S0 — Title card (6s)
  await scene('s0', async () => {
    await showCard(page, 'title', {
      project: 'AxiomForge',
      claim: 'Neuro-symbolic multi-agent policy compiler · Z3 formal proofs · <10ms verified decisions',
    });
    await page.locator('h1.name', {hasText: 'AxiomForge'}).waitFor({state: 'visible'});
  });

  // S1 — Opening Hook & Oxide-Grade Hero (18s)
  await scene(
    's1',
    async () => {
      await page.goto(plan.baseUrl, {waitUntil: 'networkidle'});
      await page.evaluate(() => window.scrollTo(0, 0));
      await page.locator('h1.af-hero__h1', {hasText: 'Enterprise policies that prove themselves safe.'}).waitFor({
        state: 'visible',
      });
      const heroLoaded = await page.locator('img.af-hero-stage__img').evaluate((img) => {
        return img instanceof HTMLImageElement && img.complete && img.naturalWidth > 0;
      });
      if (!heroLoaded) {
        throw new Error('Hero monolith image (/hero-monolith.png) failed to load.');
      }
      await page.waitForTimeout(1800);

      await pointer.click(page.getByRole('tab', {name: 'DECIDE API', exact: true}));
      await page.waitForTimeout(2200);

      await pointer.move(page.locator('.af-hero-stage__matrix'));
      await page.waitForTimeout(1600);

      await pointer.click(page.getByRole('tab', {name: 'DAG', exact: true}));
      const dagSelected = await page
        .getByRole('tab', {name: 'DAG', exact: true})
        .getAttribute('aria-selected');
      if (dagSelected !== 'true') {
        throw new Error('Expected DAG hero telemetry tab to be selected.');
      }
    },
    {
      reset: async () => {
        await page.goto(plan.baseUrl, {waitUntil: 'networkidle'});
      },
    },
  );

  // S2 — Neuro-Symbolic Z3 Architecture & Launch Deal-Desk Preset (20s)
  await scene(
    's2',
    async () => {
      await panTo(page, '#architecture', {offset: 72});
      await pointer.move(page.locator('.af-wal-chain'));
      await page.waitForTimeout(2200);

      await panTo(page, '#proofs', {offset: 72});
      await pointer.move(page.locator('.af-pillar').nth(1));
      await page.waitForTimeout(2400);

      await panTo(page, '#console', {offset: 72});
      await pointer.move(page.locator('.af-fig-drawer'));
      await page.waitForTimeout(2000);

      await panTo(page, '#presets', {offset: 72});
      await page.waitForTimeout(700);
      await pointer.click(page.locator('a.af-preset-card[href*="deal-desk"]').first());

      await page.locator('#panel-intake').waitFor({state: 'visible'});
      await page.waitForFunction(() => {
        const titleEl = document.querySelector('#policy-title');
        const textEl = document.querySelector('#policy-text');
        return (
          titleEl instanceof HTMLInputElement &&
          textEl instanceof HTMLTextAreaElement &&
          titleEl.value.toLowerCase().includes('deal-desk') &&
          textEl.value.trim().length > 200
        );
      });
      await assertZeroSecretsVisible(page);
    },
    {
      reset: async () => {
        await page.goto(plan.baseUrl, {waitUntil: 'networkidle'});
      },
    },
  );

  // S3 — Live 4-Agent Checkpointed Audit (24s)
  await scene(
    's3',
    async () => {
      await page.evaluate(() => window.scrollTo(0, 0));
      await assertZeroSecretsVisible(page);

      const forceFreshCheckbox = page
        .locator('label.wb-toggle', {hasText: 'force_fresh'})
        .locator('input[type="checkbox"]');
      if (!(await forceFreshCheckbox.isChecked())) {
        await pointer.click(forceFreshCheckbox);
      }

      const auditBtn = page.locator('#panel-intake').getByRole('button', {name: 'Audit Policy', exact: true});
      await pointer.click(auditBtn);

      await panTo(page, '#panel-trace', {offset: 68});

      // Wait cleanly for live multi-agent SSE audit + getRun() resolution (topbar v1 · UNSAFE + >=3 checkpoints)
      await page.waitForFunction(
        () => {
          const topbarText = document.querySelector('.wb-topbar')?.textContent ?? '';
          const rows = document.querySelectorAll('#panel-trace table.wb-table tbody tr').length;
          const sseLog = document.querySelector('#panel-trace pre.wb-code-block')?.textContent ?? '';
          return topbarText.includes('UNSAFE') && rows >= 3 && sseLog.includes('run_completed');
        },
        null,
        {timeout: 95000},
      );

      await pointer.move(page.locator('#panel-trace table.wb-table tbody tr').last());
      await assertZeroSecretsVisible(page);
    },
    {
      reset: async () => {
        if (await page.locator('text=HTTP 429').isVisible().catch(() => false)) {
          await page.waitForTimeout(14000);
        }
        await page.goto(`${plan.baseUrl}/app?preset=deal-desk`, {waitUntil: 'networkidle'});
        await page.waitForFunction(() => {
          const textEl = document.querySelector('#policy-text');
          return textEl instanceof HTMLTextAreaElement && textEl.value.trim().length > 200;
        });
      },
    },
  );

  // S4 — Z3 Proved Defects & UNSAT Cores (24s)
  // Keep #panel-verification (highlighted verbatim clauses + Z3 counterexample JSON) on screen through ~19s
  // so captions 1-3 sync visually with the UNSAT-core clause highlights, then click Send to Decision API on caption 4.
  await scene(
    's4',
    async () => {
      const s4Start = Date.now();
      await panTo(page, '#panel-verification', {offset: 68});
      await page.locator('#panel-verification .status-pill--danger', {hasText: 'UNSAFE'}).waitFor({
        state: 'visible',
      });
      await page.waitForTimeout(2400);

      const defectItems = page.locator('#panel-verification .wb-defect-item');
      const count = await defectItems.count();
      if (count < 1) {
        throw new Error('Expected at least 1 Z3 proved defect on Deal-Desk v1.');
      }

      if (count >= 2) {
        await pointer.click(defectItems.nth(1));
        await page.waitForTimeout(2800);
      }

      // If an INVARIANT BREACH defect exists, highlight it briefly to showcase 60% margin breach detection
      const breachItem = page.locator('#panel-verification .wb-defect-item', {hasText: 'INVARIANT BREACH'}).first();
      if (await breachItem.isVisible().catch(() => false)) {
        await pointer.click(breachItem);
        await page.waitForTimeout(2800);
      }

      await pointer.click(defectItems.nth(0));
      await page.waitForTimeout(1400);

      const sendBtn = page.locator('#panel-verification').getByRole('button', {
        name: 'Send to Decision API',
        exact: true,
      });
      if (!(await sendBtn.isVisible())) {
        for (let i = 0; i < count; i++) {
          await pointer.click(defectItems.nth(i));
          if (await sendBtn.isVisible()) break;
        }
      }

      const markCount = await page.locator('#panel-verification mark.wb-clause-mark').count();
      if (markCount < 1) {
        throw new Error('Expected verbatim highlighted <mark> source clause segments.');
      }

      await pointer.move(page.locator('#panel-verification mark.wb-clause-mark').first());
      await page.waitForTimeout(2200);
      await pointer.move(page.locator('#panel-verification pre.wb-code-block').first());

      // Hold on the highlighted verbatim clauses + counterexample until ~19.2s (when caption 4 starts)
      const elapsedMs = Date.now() - s4Start;
      if (elapsedMs < 19200) {
        await page.waitForTimeout(19200 - elapsedMs);
      }

      await pointer.click(sendBtn);
      await page.waitForTimeout(900);
      await assertZeroSecretsVisible(page);
    },
    {
      reset: async () => {
        await panTo(page, '#panel-verification', {offset: 68});
      },
    },
  );

  // S5 — MONEY SHOT: Auto-Repair, Redlines & Formal Proof Certificate (30s)
  await scene(
    's5',
    async () => {
      await panTo(page, '#panel-mediation', {offset: 68});
      const repairBtn = page.locator('#panel-mediation').getByRole('button', {
        name: 'Auto-Repair & Prove',
        exact: true,
      });
      await pointer.click(repairBtn);

      // Wait cleanly for live PolicyMediator + Z3 4-proof re-verification to hit CERTIFIED_SAFE
      await page.waitForFunction(
        () => {
          const topbarText = document.querySelector('.wb-topbar')?.textContent ?? '';
          const redlines = document.querySelectorAll('#panel-mediation .wb-redline-card').length;
          const tilesText = document.querySelector('#panel-mediation .wb-score-grid')?.textContent ?? '';
          return topbarText.includes('CERTIFIED_SAFE') && redlines >= 1 && tilesText.includes('-> 0');
        },
        null,
        {timeout: 95000},
      );

      await panTo(page, '#panel-mediation', {offset: 68});
      await page.waitForTimeout(1400);

      const certBtn = page.locator('#panel-mediation').getByRole('button', {
        name: 'Download Proof Certificate (.json)',
        exact: true,
      });
      const downloadPromise = page.waitForEvent('download', {timeout: 15000}).catch(() => null);
      await pointer.click(certBtn);
      await downloadPromise;

      await pointer.move(page.locator('#panel-mediation .wb-redline-card').first());
      await assertZeroSecretsVisible(page);
    },
    {
      reset: async () => {
        if (await page.locator('text=HTTP 429').isVisible().catch(() => false)) {
          await page.waitForTimeout(15000);
        }
        await panTo(page, '#panel-mediation', {offset: 68});
      },
    },
  );

  // S6 — Sub-10ms Proof-Carrying /decide API (22s)
  await scene(
    's6',
    async () => {
      await panTo(page, '#panel-decide', {offset: 68});
      const decideTab = page.getByRole('tab', {name: 'Decision Playground (/decide)', exact: true});
      if ((await decideTab.getAttribute('aria-selected')) !== 'true') {
        await pointer.click(decideTab);
      }

      // Populate the exact former Strategic Fast-Track + low-margin loophole deal ($250k ARR, 32% discount, 54% margin, VP approved)
      const arrInput = page.locator('#decide-field-arr_usd');
      if (await arrInput.isVisible().catch(() => false)) {
        await arrInput.fill('250000');
      }
      const discInput = page.locator('#decide-field-discount_pct');
      if (await discInput.isVisible().catch(() => false)) {
        await discInput.fill('32');
      }
      const marginInput = page.locator('#decide-field-gross_margin_pct');
      if (await marginInput.isVisible().catch(() => false)) {
        await marginInput.fill('54');
      }
      const termsInput = page.locator('#decide-field-payment_terms_days');
      if (await termsInput.isVisible().catch(() => false)) {
        await termsInput.fill('90');
      }
      const tierSelect = page.locator('#decide-field-customer_tier');
      if (await tierSelect.isVisible().catch(() => false)) {
        await tierSelect.selectOption('enterprise').catch(() => {});
      }
      const vpCheck = page.locator('#decide-field-vp_approved');
      if ((await vpCheck.isVisible().catch(() => false)) && !(await vpCheck.isChecked())) {
        await vpCheck.check();
      }
      await page.waitForTimeout(900);

      const evalBtn = page.locator('#panel-decide').getByRole('button', {
        name: 'Evaluate (/decide)',
        exact: true,
      });
      await pointer.click(evalBtn);

      await page.locator('#panel-decide .status-pill--success', {hasText: 'Z3 VERIFIED'}).waitFor({
        state: 'visible',
        timeout: 15000,
      });
      await page.locator('#panel-decide', {hasText: 'proof_hash:'}).waitFor({state: 'visible'});

      await panTo(page, '#panel-decide .wb-redline-card', {offset: 140});
      await page.waitForTimeout(1600);

      const copyBtn = page.locator('#panel-decide').getByRole('button', {name: /Copy curl|Copied curl/});
      if (await copyBtn.isVisible()) {
        await pointer.click(copyBtn);
      }
      await assertZeroSecretsVisible(page);
    },
    {
      reset: async () => {
        await panTo(page, '#panel-decide', {offset: 68});
      },
    },
  );

  // S7 — Parallel Raw-LLM vs. Z3 Ablation Bench (24s)
  await scene(
    's7',
    async ({take}) => {
      await panTo(page, '#panel-decide', {offset: 68});
      const ablateTab = page.getByRole('tab', {name: 'Raw-LLM vs. Z3 Ablation (/ablate)', exact: true});
      if ((await ablateTab.getAttribute('aria-selected')) !== 'true') {
        await pointer.click(ablateTab);
      }
      await page.waitForTimeout(700);

      const runAblateBtn = page.locator('#panel-decide').getByRole('button', {
        name: 'Run Raw-LLM vs. Z3 Ablation',
        exact: true,
      });
      await pointer.click(runAblateBtn);

      await page.waitForFunction(
        () => {
          const panel = document.querySelector('#panel-decide');
          if (!panel) return false;
          const btn = Array.from(panel.querySelectorAll('button')).find((b) =>
            (b.textContent || '').includes('Ablation'),
          );
          const stillLoading = btn ? (btn.textContent || '').includes('Running Parallel') : false;
          const rows = panel.querySelectorAll('table.wb-table tbody tr').length;
          const tiles = panel.querySelectorAll('.wb-score-tile').length;
          return !stillLoading && tiles >= 4 && rows >= 2;
        },
        null,
        {timeout: 95000},
      );

      // Verify zero transient upstream 429 ERR rows on screen (retake cleanly after TPM window clears if needed)
      const tableText = (await page.locator('#panel-decide table.wb-table').textContent()) || '';
      if (tableText.includes('ERR:') && take < 3) {
        throw new Error('Ablation row hit transient upstream provider 429; waiting for TPM window and retaking cleanly.');
      }

      const speedupText = await page
        .locator('#panel-decide .wb-score-tile')
        .nth(3)
        .textContent();
      console.log(`[s7] Observed live ablation speedup tile (take ${take}): ${(speedupText || '').trim()}`);

      await pointer.move(page.locator('#panel-decide .wb-score-tile').nth(3));
      await page.waitForTimeout(1400);
      await pointer.move(page.locator('#panel-decide table.wb-table tbody tr').first());
      await assertZeroSecretsVisible(page);
    },
    {
      reset: async () => {
        // Let the 60s rolling token/RPM bucket clear before the clean retake (this reset pause is cut out by compose.py)
        await page.waitForTimeout(18000);
        await panTo(page, '#panel-decide', {offset: 68});
      },
    },
  );

  // S8 — Outro card (8s)
  await scene('s8', async () => {
    await showCard(page, 'outro', {
      repo: 'https://github.com/Dotman-Bei/axiomforge',
      track: 'Zyrelyx Global AI Hackathon · Live: axiomforge.51-20-253-44.sslip.io',
    });
    await page.locator('.qr svg').waitFor({state: 'visible'});
    await page.locator('p.repo', {hasText: 'https://github.com/Dotman-Bei/axiomforge'}).waitFor({
      state: 'visible',
    });
  });
});
