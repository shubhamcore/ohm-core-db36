import { test, expect } from '@playwright/test';

test('physical worksheet distinguishes planning, measurements and completed team checks', async ({ page, request }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'CAD Blueprints, BOM & Safety', exact: true }).click();
  await page.getByText('Physical prototype: cut list, depth check and verification worksheet', { exact: true }).click();
  const result = page.getByTestId('physical-result');
  await expect(result).toContainText('incomplete');
  await page.getByRole('spinbutton', { name: 'Planning PCB component height' }).fill('14');
  await expect(page.getByText('-3.1 mm', { exact: true })).toBeVisible();
  await expect(result).toContainText('not measured');
  const fields: Record<string, string> = {
    'Measured outside width (mm)': '480', 'Measured outside height (mm)': '860', 'Measured outside depth (mm)': '145',
    'Rear inner face to nearest closed-door internal feature (mm)': '121', 'Rear inner face to highest fixed internal projection (mm)': '110.1',
    'Door-plane measurement uncertainty (±mm)': '1', 'Projection measurement uncertainty (±mm)': '1', 'Measured opening angle (degrees)': '110',
  };
  for (const [name, value] of Object.entries(fields)) await page.getByRole('spinbutton', { name, exact: true }).fill(value);
  await expect(result).toContainText('checks pending');
  await expect(result).toContainText('8.9 mm');
  for (const checkbox of await page.getByRole('checkbox').all()) await checkbox.check();
  await expect(result).toContainText('ready for team review');
  await page.getByRole('spinbutton', { name: 'Door-plane measurement uncertainty (±mm)', exact: true }).fill('0');
  await expect(result).toContainText('rework');
  const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('button', { name: 'Download physical worksheet', exact: true }).click()]);
  expect(download.suggestedFilename()).toBe('physical-model-worksheet.json');
  for (const name of ['Printable build and verification guide', 'Physical kit instructions', '1:1 model placement sheet']) {
    const response = await request.get((await page.getByRole('link', { name, exact: true }).getAttribute('href'))!);
    expect(response.status()).toBe(200);
  }
  await page.evaluate(() => window.scrollTo(0, 0));
  await page.screenshot({ path: 'test-results/physical-verification.png', fullPage: true });
});
