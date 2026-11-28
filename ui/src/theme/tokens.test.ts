import { describe, expect, it } from 'vitest';
import { applyTokens, relativeLuminance, tokens } from './tokens';

describe('theme tokens', () => {
  it('calculates WCAG luminance and validates colors', () => {
    expect(relativeLuminance('#000000')).toBe(0);
    expect(relativeLuminance('#ffffff')).toBe(1);
    expect(relativeLuminance('#fff')).toBe(relativeLuminance('#ffffff'));
    expect(relativeLuminance(tokens.colors.bg)).toBeLessThan(0.2);
    expect((relativeLuminance(tokens.colors.text) + 0.05) / (relativeLuminance(tokens.colors.bg) + 0.05)).toBeGreaterThanOrEqual(4.5);
    expect(() => relativeLuminance('#12')).toThrow();
    expect(() => relativeLuminance('red')).toThrow();
  });
  it('applies CSS variables', () => {
    const element = document.createElement('div');
    applyTokens(element);
    expect(element.style.getPropertyValue('--fu-bg')).toBe(tokens.colors.bg);
    expect(element.style.getPropertyValue('--fu-panel-alt')).toBe(tokens.colors.panelAlt);
  });
});
