import { describe, it, expect, afterEach, vi } from 'vitest';

/**
 * The module reads `PUBLIC_OFF_BASE_URL` from `$env/dynamic/public` at call
 * time, so each test stubs that module to control the configured base.
 */
async function loadWithBase(baseUrl: string | undefined) {
	vi.resetModules();
	vi.doMock('$env/dynamic/public', () => ({
		env: baseUrl === undefined ? {} : { PUBLIC_OFF_BASE_URL: baseUrl }
	}));
	return import('./environmentalCost');
}

describe('buildEnvironmentalCostLogoUrl', () => {
	afterEach(() => {
		vi.doUnmock('$env/dynamic/public');
		vi.resetModules();
	});

	it('swaps the world. subdomain for static. on the configured host', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase('https://world.openfoodfacts.net');
		expect(buildEnvironmentalCostLogoUrl(2464.03, 102.67, '100g')).toBe(
			'https://static.openfoodfacts.net/images/environmental-cost/v1/2464-103-g.svg'
		);
	});

	it('keeps the .org TLD when the API host uses it', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase('https://world.openfoodfacts.org');
		expect(buildEnvironmentalCostLogoUrl(2464.03, 102.67, '100g')).toBe(
			'https://static.openfoodfacts.org/images/environmental-cost/v1/2464-103-g.svg'
		);
	});

	it('rounds both ECS values to integers (Math.round, half up)', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase('https://world.openfoodfacts.net');
		// 0.5 rounds up, 2.4 rounds down.
		expect(buildEnvironmentalCostLogoUrl(0.5, 2.4, '100g')).toBe(
			'https://static.openfoodfacts.net/images/environmental-cost/v1/1-2-g.svg'
		);
	});

	it('Supports ecsPer values of 100g and 100ml', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase('https://world.openfoodfacts.net');
		// 0.5 rounds up, 2.4 rounds down.
		expect(buildEnvironmentalCostLogoUrl(4, 2, '100g')).toBe(
			'https://static.openfoodfacts.net/images/environmental-cost/v1/4-2-g.svg'
		);
		expect(buildEnvironmentalCostLogoUrl(4, 2, '100ml')).toBe(
			'https://static.openfoodfacts.net/images/environmental-cost/v1/4-2-ml.svg'
		);
		expect(buildEnvironmentalCostLogoUrl(4, 2)).toBe(
			'https://static.openfoodfacts.net/images/environmental-cost/v1/4-2-g.svg'
		);
	});

	it('falls back to the production host when the base is not configured', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase(undefined);
		expect(buildEnvironmentalCostLogoUrl(10, 20, '100g')).toBe(
			'https://static.openfoodfacts.org/images/environmental-cost/v1/10-20-g.svg'
		);
	});

	it('treats an empty base as not configured', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase('  ');
		expect(buildEnvironmentalCostLogoUrl(10, 20, '100g')).toBe(
			'https://static.openfoodfacts.org/images/environmental-cost/v1/10-20-g.svg'
		);
	});

	it('leaves a host without world. unchanged and strips a trailing slash', async () => {
		const { buildEnvironmentalCostLogoUrl } = await loadWithBase(
			'https://static.openfoodfacts.net/'
		);
		expect(buildEnvironmentalCostLogoUrl(1, 2, '100g')).toBe(
			'https://static.openfoodfacts.net/images/environmental-cost/v1/1-2-g.svg'
		);
	});
});
