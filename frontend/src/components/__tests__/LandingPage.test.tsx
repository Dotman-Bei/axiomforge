// frontend/src/components/__tests__/LandingPage.test.tsx
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { LandingPage } from '../LandingPage';
import type { PolicyPreset } from '../../types/api';

const SAMPLE_PRESETS: PolicyPreset[] = [
  {
    preset_key: 'deal-desk',
    title: 'Enterprise SaaS Deal-Desk & Margin Governance',
    domain_summary: 'Gross margin floor (<60%), discounting, and VP escalation rules.',
    clause_count: 18,
    policy_text: 'Clause 1...',
    adversarial_cases: [],
  },
  {
    preset_key: 'credit-underwriting',
    title: 'Commercial Credit Underwriting & Sanctions',
    domain_summary: 'FICO, DTI, collateral ratio, and hard sanctions prohibition.',
    clause_count: 15,
    policy_text: 'Clause 1...',
    adversarial_cases: [],
  },
  {
    preset_key: 'data-access',
    title: 'Regulated Healthcare & Financial Data-Access',
    domain_summary: 'PHI classification, MFA mandate, BAA verification, and bulk export controls.',
    clause_count: 14,
    policy_text: 'Clause 1...',
    adversarial_cases: [],
  },
];

describe('LandingPage (Oxide-reference landing architecture)', () => {
  afterEach(() => {
    cleanup();
  });

  it('renders all key sections, interactive terminal tabs, and zero-login preset links', () => {
    const onNavigate = vi.fn();
    render(<LandingPage presets={SAMPLE_PRESETS} onNavigate={onNavigate} />);

    expect(screen.getByRole('heading', { level: 1 }).textContent).toBe(
      'Enterprise policies that prove themselves safe.',
    );
    expect(screen.getByText('FIG. 1 · AXIOMFORGE VERIFICATION WORKBENCH')).toBeTruthy();
    expect(screen.getByText('01 CONTRADICTIONS')).toBeTruthy();
    expect(screen.getByText('02 COVERAGE GAPS')).toBeTruthy();
    expect(screen.getByText('03 SHADOWED RULES')).toBeTruthy();
    expect(screen.getByText('04 SAFETY INVARIANTS')).toBeTruthy();

    // Switch hero terminal tab
    fireEvent.click(screen.getByRole('tab', { name: 'DECIDE API' }));
    expect(screen.getByText(/pol_dd01\/decide/)).toBeTruthy();

    // Click preset launch card routes directly to /app?preset=deal-desk
    const dealDeskLink = screen.getByRole('link', {
      name: /Enterprise SaaS Deal-Desk & Margin Governance/i,
    });
    expect(dealDeskLink.getAttribute('href')).toBe('/app?preset=deal-desk');
    fireEvent.click(dealDeskLink);
    expect(onNavigate).toHaveBeenCalledWith('/app?preset=deal-desk');
  });

  it('renders fallback preset links even before live presets load', () => {
    const onNavigate = vi.fn();
    render(<LandingPage presets={[]} onNavigate={onNavigate} />);
    const creditLink = screen.getByRole('link', {
      name: /Commercial Credit Underwriting/i,
    });
    expect(creditLink.getAttribute('href')).toBe('/app?preset=credit-underwriting');
    fireEvent.click(creditLink);
    expect(onNavigate).toHaveBeenCalledWith('/app?preset=credit-underwriting');
  });
});
