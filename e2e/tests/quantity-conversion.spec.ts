import { expect, test } from '@playwright/test';

for (const { edit, expectedGrams, description } of [
	{ edit: '', expectedGrams: '0', description: 'clears the quantity' },
	{ edit: '4', expectedGrams: '800', description: 'restores the original quantity' }
]) {
	test(`a late conversion is ignored when the user ${description}`, async ({ page }) => {
		const releaseConversion = Promise.withResolvers<void>();
		const conversionStarted = Promise.withResolvers<void>();
		await page.route('**/*', (route) => {
			const { hostname } = new URL(route.request().url());
			return hostname === 'localhost' || hostname === '127.0.0.1'
				? route.continue()
				: route.abort();
		});
		await page.route('**/v1/convert-quantity?*', async (route) => {
			if (new URL(route.request().url()).searchParams.get('value') === '6') {
				await route.fulfill({ json: { quantity_g: 1200 } });
				return;
			}
			conversionStarted.resolve();
			await releaseConversion.promise;
			await route.fulfill({ json: { quantity_g: 333 } });
		});

		await page.goto('/');
		await page.waitForLoadState('networkidle');
		await page.locator('.locale-selector select').selectOption('fr-FR');
		await page.getByRole('link', { name: 'Notez une recette' }).click();
		await page
			.locator('#recipe-text')
			.fill('1 pâte brisée (150g)\n4 pommes bio\n50g de sucre\n30g de beurre origine France');
		await page.getByRole('button', { name: 'Noter la recette' }).click();
		await expect(page).toHaveURL(/\/score$/);

		const quantity = page.locator('[id^="ingredient-quantity-"]').nth(1);
		const grams = page.locator('[id^="ingredient-grams-"]').nth(1);
		await expect(quantity).toHaveValue('4');
		await quantity.fill('5');
		await conversionStarted.promise;
		await expect(grams.locator('.loading')).toBeVisible();

		await quantity.fill(edit);
		releaseConversion.resolve();
		await expect(grams.locator('.loading')).toHaveCount(0);
		await expect(grams).toHaveText(expectedGrams);

		await quantity.fill('6');
		await expect(grams).toHaveText('1200');
	});
}
