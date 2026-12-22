// frontend/src/styles/__tests__/tokens.test.ts
/// <reference types="vite/client" />
import { describe, expect, it } from 'vitest';
import indexHtml from '../../../index.html?raw';
import tokensCss from '../tokens.css?raw';

describe('Oxide-reference design tokens and HTML shell', () => {
  it('loads IBM Plex Sans and IBM Plex Mono in index.html with obsidian canvas root', () => {
    expect(indexHtml).toContain('IBM+Plex+Sans');
    expect(indexHtml).toContain('IBM+Plex+Mono');
    expect(indexHtml).toContain('id="root"');
    expect(indexHtml).toContain('/src/main.tsx');
  });

  it('defines all recorded Oxide hex color roles, fonts, radii and reduced-motion rules', () => {
    const requiredTokens = [
      '--bg-canvas: #0A0E11;',
      '--bg-canvas-alt: #0B0E12;',
      '--bg-surface: #12161A;',
      '--bg-console: #181A1D;',
      '--bg-inset: #06090B;',
      '--text-primary: #DEDEDE;',
      '--text-secondary: #9D9E9F;',
      '--text-muted: #6C6E70;',
      '--border-subtle: #1F2124;',
      '--border-strong: #2E3134;',
      '--accent: #00D892;',
      '--accent-surface: #002923;',
      '--accent-surface-hover: #003E32;',
      '--accent-border: #057351;',
      '--status-success: #00D892;',
      '--status-danger: #D95B7A;',
      '--status-warning: #E2A84B;',
      '--radius-sm: 2px;',
      '--radius-md: 4px;',
    ];
    for (const token of requiredTokens) {
      expect(tokensCss).toContain(token);
    }
    expect(tokensCss).toContain("'IBM Plex Sans'");
    expect(tokensCss).toContain("'IBM Plex Mono'");
    expect(tokensCss).toContain('prefers-reduced-motion');
  });
});
