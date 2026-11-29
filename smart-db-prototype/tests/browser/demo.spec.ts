import { test, expect } from '@playwright/test';

test('jury flow: inspect, inject, lock out, shed, calculate, export and download', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', e => errors.push(e.message));
  await page.goto('/');
  await expect(page.getByText('SIMULATION', { exact: true })).toBeVisible();
  await expect(page.locator('canvas').first()).toBeVisible();
  await page.getByRole('button', { name: '3/4 Open Inspection', exact: true }).click();
  await page.getByRole('button', { name: 'Exploded CAD Layers', exact: true }).click();
  await page.screenshot({ path: 'test-results/desktop-twin.png', fullPage: true });
  await page.getByRole('button', { name: 'Live Ohm OS & 36-Ch Fault Lab', exact: true }).click();
  await expect(page.getByRole('button', { name: /^Toggle relay / })).toHaveCount(36);
  await page.getByRole('button', { name: 'Arc Fixture (Y04)', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Toggle relay Y04', exact: true })).toBeDisabled();
  await page.getByRole('button', { name: 'Toggle MCB Y04', exact: true }).click();
  await page.getByRole('button', { name: 'Toggle MCB Y04', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Toggle relay Y04', exact: true })).toBeDisabled();
  await page.screenshot({ path: 'test-results/desktop-fault-lab.png', fullPage: true });
  await page.getByRole('button', { name: 'Grid Outage Triage', exact: true }).click();
  await expect(page.getByRole('button', { name: 'Toggle relay Y04', exact: true })).toBeDisabled();
  await expect(page.getByRole('button', { name: 'Toggle relay R03', exact: true })).toBeDisabled();
  await page.getByRole('button', { name: 'Reset Demo', exact: true }).click();
  await page.getByRole('button', { name: '38mA Leakage (B05)', exact: true }).click();
  await expect(page.locator('button[aria-label^="Toggle relay "]:disabled')).toHaveCount(36);
  await page.getByRole('button', { name: 'Reset Demo', exact: true }).click();
  await page.getByRole('button', { name: 'Inverter & Battery Stack', exact: true }).click();
  await page.getByRole('button', { name: 'Simulate Grid Outage Now', exact: true }).click();
  await expect(page.getByText('3.5 h', { exact: true })).toBeVisible();
  await page.screenshot({ path: 'test-results/desktop-stack.png', fullPage: true });
  await page.getByRole('slider', { name: 'Constant solar DC input' }).fill('3800');
  await expect(page.getByText('PV covers load', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'CAD Blueprints, BOM & Safety', exact: true }).click();
  for (let i = 1; i <= 5; i++) {
    await page.getByRole('button', { name: `Sheet 0${i}`, exact: true }).click();
    await expect(page.locator('main img').first()).toBeVisible();
    // Layout visibility can precede image decoding on a cold CI browser.
    await expect.poll(() => page.locator('main img').first().evaluate((img: HTMLImageElement) => img.complete && img.naturalWidth > 0)).toBeTruthy();
  }
  const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Export demo evidence' }).click()]);
  expect(download.suggestedFilename()).toBe('ohm-core-demo-evidence.json');
  await page.getByRole('button', { name: 'Studio Renders & Fab Kit (STL/SVG)', exact: true }).click();
  await expect(page.getByRole('link', { name: 'Download CAD File' })).toHaveCount(5);
  await page.screenshot({ path: 'test-results/desktop-fabrication.png', fullPage: true });
  expect(errors).toEqual([]);
});

test('mobile navigation, keyboard render preview and asset links', async ({ page, request }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await page.getByRole('button', { name: 'Studio Renders & Fab Kit (STL/SVG)', exact: true }).click();
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBeTruthy();
  const render = page.getByRole('button', { name: /01 · Closed Smart DB/ });
  await render.focus(); await page.keyboard.press('Enter');
  await expect(page.getByRole('dialog')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toHaveCount(0);
  for (const href of await page.getByRole('link').evaluateAll(links => links.map(a => (a as HTMLAnchorElement).href))) {
    const response = await request.get(href); expect(response.status()).toBe(200);
  }
  await page.screenshot({ path: 'test-results/mobile-fabrication.png', fullPage: true });
});
