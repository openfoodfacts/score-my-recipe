/**
 * @fileoverview Environmental cost logo URL builder
 *
 * The environmental cost score is shown as a static SVG served by Open Food
 * Facts. The asset name is derived from the two ECS values returned by the
 * backend (`ecsPerProduct` and `ecsPer100gOr100ml`), rounded to integers.
 *
 * The static host shares the Open Food Facts TLD configured for the API
 * (`PUBLIC_OFF_BASE_URL`, e.g. `https://world.openfoodfacts.net`): we serve it
 * from the same host with the `world.` subdomain swapped for `static.`.
 */

import { env } from '$env/dynamic/public';

/** Base host used when `PUBLIC_OFF_BASE_URL` is not configured. */
const DEFAULT_OFF_BASE_URL = 'https://world.openfoodfacts.org';

/**
 * Return the Open Food Facts static host, based on `PUBLIC_OFF_BASE_URL`.
 *
 * The `world.` subdomain is swapped for `static.` (the API and the static
 * assets live on the same TLD). When no base is configured we fall back to
 * the production host. The substitution is a no-op when `world.` is absent.
 *
 * @returns The static base URL, without a trailing slash.
 */
export function offStaticBaseUrl(): string {
	const base = env.PUBLIC_OFF_BASE_URL?.trim() || DEFAULT_OFF_BASE_URL;
	return base.replace('world.', 'static.').replace(/\/+$/, '');
}

/**
 * Build the environmental cost logo URL for a recipe's ECS values.
 *
 * @param ecsPerProduct - Total ECS of the recipe (`ecsPerProduct`).
 * @param ecsPer100gOr100ml - ECS of the recipe per 100g or 100ml.
 * @param ecsPer - The unit of the ECS per value, either `100g` or `100ml`.
 * @returns The absolute URL of the environmental cost SVG.
 */
export function buildEnvironmentalCostLogoUrl(
	ecsPerProduct: number,
	ecsPer100gOr100ml: number,
	ecsPer: string
): string {
	const product = Math.round(ecsPerProduct);
	const per100 = Math.round(ecsPer100gOr100ml);
	const ecsPerUnit = ecsPer === '100ml' ? 'ml' : 'g'; // default to g if unknown
	return `${offStaticBaseUrl()}/images/environmental-cost/v1/${product}-${per100}-${ecsPerUnit}.svg`;
}
