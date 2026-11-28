export const tokens = {
  colors: {
    bg: '#16181c', panel: '#202329', panelAlt: '#292e36', border: '#414853',
    text: '#f2f5f7', textMuted: '#aeb7c2', accent: '#69b7ff', warning: '#f3bd54',
    error: '#f27676', success: '#65d39a',
  },
  fonts: {
    ui: 'Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    mono: '"SFMono-Regular", Consolas, "Liberation Mono", monospace',
  },
  spacing: { xs: '4px', sm: '8px', md: '12px', lg: '16px', xl: '24px' },
  radius: { sm: '4px', md: '8px', lg: '12px' },
} as const;

function parseHex(hex: string): [number, number, number] {
  if (!/^#(?:[\da-f]{3}|[\da-f]{6})$/i.test(hex)) throw new Error(`Invalid hex color: ${hex}`);
  const value = hex.slice(1);
  const expanded = value.length === 3 ? value.split('').map((part) => part + part).join('') : value;
  return [0, 2, 4].map((index) => Number.parseInt(expanded.slice(index, index + 2), 16) / 255) as [number, number, number];
}

export function relativeLuminance(hex: string): number {
  return parseHex(hex).map((channel) => channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4)
    .reduce((sum, channel, index) => sum + channel * [0.2126, 0.7152, 0.0722][index], 0);
}

const kebab = (name: string) => name.replace(/[A-Z]/g, (letter) => `-${letter.toLowerCase()}`);

export function applyTokens(root: HTMLElement): void {
  for (const [groupName, group] of Object.entries(tokens)) {
    for (const [name, value] of Object.entries(group)) {
      root.style.setProperty(`--fu-${kebab(groupName === 'colors' || groupName === 'fonts' ? name : `${groupName}-${name}`)}`, value);
    }
  }
}
