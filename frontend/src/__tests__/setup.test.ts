// frontend/src/__tests__/setup.test.ts
import { describe, expect, it } from 'vitest';

describe('frontend-data workspace scaffold', () => {
  it('runs TypeScript strict tests in jsdom', () => {
    expect(typeof window).toBe('object');
    expect(typeof document).toBe('object');
  });
});
