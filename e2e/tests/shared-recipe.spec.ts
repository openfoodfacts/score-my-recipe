import { test, expect, type Page } from '@playwright/test';

/**
 * Recipe text exercised by the integration backend fixture.
 * Keep in sync with server/tests/data/capture_parse_text.py.
 */
const RECIPE_TEXT = `1 pâte brisée (150g)
4 pommes bio
50g de sucre
30g de beurre origine France`;

/** Title used for the recipe shared in these tests. */
const RECIPE_TITLE = 'E2E Shared Apple Pie';

/** Optional description used to verify metadata round-trips through the link. */
const RECIPE_DESCRIPTION = 'A simple apple pie shared between users.';

/**
 * Open /score through the /add form so the score page has a real parsed recipe.
 * The score auto-computes after the 3s inactivity timer; wait for its logo.
 */
async function scoreRecipe(page: Page, title: string, description: string) {
	await page.goto('/');
	await page.waitForLoadState('networkidle');

	await page.getByRole('link', { name: 'Score a recipe' }).click();
	await expect(page).toHaveURL(/\/add$/);

	await page.locator('#recipe-title').fill(title);
	await page.locator('#recipe-description').fill(description);
	await page.locator('#recipe-text').fill(RECIPE_TEXT);
	await page.getByRole('button', { name: 'Score recipe' }).click();

	await expect(page).toHaveURL(/\/score$/);
	await expect(page.locator('img.h-32')).toBeVisible({ timeout: 15_000 });
}

test.describe('Shared recipes', () => {
	test.setTimeout(90_000);

	test('copy a link, open it as another user, and save a local copy', async ({ page, context }) => {
		// Clipboard read is needed to retrieve the copied URL.
		await context.grantPermissions(['clipboard-read', 'clipboard-write']);

		await scoreRecipe(page, RECIPE_TITLE, RECIPE_DESCRIPTION);

		// 1. Open the share panel, then copy the link from it. The panel closes
		//    once the copy button is used.
		await page.getByRole('button', { name: 'Share recipe' }).click();
		const sharePanel = page.getByRole('dialog', { name: 'Share recipe' });
		await expect(sharePanel).toBeVisible();
		await expect(sharePanel.getByLabel('Share link')).toHaveValue(/\/score\?shared=v1\./);
		await sharePanel.getByRole('button', { name: 'Copy link' }).click();
		await expect(page.getByText(/Link copied/)).toBeVisible();
		await expect(sharePanel).toBeHidden();

		const sharedUrl = await page.evaluate(() => navigator.clipboard.readText());
		expect(sharedUrl).toMatch(/\/score\?shared=v1\./);

		// 2. Open the link in a fresh context: a different user with no
		//    localStorage. This proves the recipe travels in the URL only.
		const otherUser = await context.browser()!.newContext();
		const otherPage = await otherUser.newPage();
		try {
			await otherPage.goto(sharedUrl);
			await otherPage.waitForLoadState('networkidle');

			// 3. The recipe content is restored...
			await expect(otherPage.locator('#recipe-title')).toHaveValue(RECIPE_TITLE);
			await expect(otherPage.locator('#recipe-description')).toHaveValue(RECIPE_DESCRIPTION);
			await expect(otherPage.getByText('4 ingredient(s) added', { exact: true })).toBeVisible();
			// ...and the score recomputes from the shared ingredients.
			await expect(otherPage.locator('#green-score-logo')).toBeVisible({ timeout: 15_000 });

			// 4. The shared payload is stripped from the URL after loading.
			await expect(otherPage).toHaveURL(/\/score$/);

			// 5. Saving turns the shared draft into a normal local recipe.
			await otherPage.getByRole('button', { name: 'Save recipe' }).click();
			const dialog = otherPage.getByRole('dialog');
			await expect(dialog).toBeVisible();
			await dialog.getByRole('button', { name: 'Save', exact: true }).click();
			await expect(otherPage).toHaveURL(/\/score\?recipe=/, { timeout: 15_000 });
		} finally {
			await otherUser.close();
		}
	});

	test('an invalid shared link shows an error and keeps the parameter', async ({ page }) => {
		await page.goto('/score?shared=v1.garbage');
		await page.waitForLoadState('networkidle');

		// The invalid-link warning is shown...
		await expect(page.getByText('This shared recipe link is invalid or corrupted.')).toBeVisible();
		// ...with an empty editor below it.
		await expect(page.locator('#recipe-title')).toHaveValue('');
		// The parameter is intentionally kept so a refresh re-shows the error.
		await expect(page).toHaveURL(/\/score\?shared=v1\.garbage$/);
	});
});
