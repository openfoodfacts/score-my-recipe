/**
 * @fileoverview Validation for untrusted recipe payloads.
 *
 * Shared between the localStorage reader (`$lib/storage/savedRecipes`) and the
 * stateless share-link decoder (`$lib/share/sharedRecipe`). Both consume data
 * that may be corrupt or tampered with, so the same shape checks apply: anything
 * that fails validation is rejected by the caller.
 *
 * Plain TypeScript (no Svelte runes) so it can be unit-tested in Node.
 */
import type { Ingredient } from '$lib/types/ingredient';
import type { SavedRecipeInput } from '$lib/types/savedRecipe';

/** Whether `value` is a non-null, non-array object. */
export function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

/**
 * Minimal validation for a stored ingredient.
 *
 * The UI relies on `labels` being an array and on the two seasonality flags
 * being booleans, so an ingredient missing them is considered corrupt.
 */
export function isStoredIngredient(value: unknown): value is Ingredient {
	if (!isRecord(value)) return false;
	return (
		typeof value.id === 'string' &&
		typeof value.name === 'string' &&
		Array.isArray(value.labels) &&
		value.labels.every(
			(label) => label !== null && isRecord(label) && typeof label?.label === 'string'
		) &&
		typeof value.isFreshPlant === 'boolean' &&
		typeof value.isInSeason === 'boolean'
	);
}

/**
 * Normalise an ingredient written before names and matches were split.
 *
 * Older payloads stored the user's wording *as* the match: a `codifiedIngredient`
 * that was not resolved to the taxonomy (`isInTaxonomy === false`) carried the
 * typed text in its `id`. A match must now be a real taxonomy node, so such an
 * entry is dropped to `null` ("not matched"), which is exactly what it was.
 * The stored `name` is kept untouched.
 */
export function normalizeStoredIngredient(ingredient: Ingredient): Ingredient {
	const match = ingredient.codifiedIngredient;
	if (!match || match.isInTaxonomy) return ingredient;
	return { ...ingredient, codifiedIngredient: null };
}

/**
 * Parse the content fields of a recipe (`title`, `description`, `ingredients`,
 * `country`), returning a `SavedRecipeInput` or null when invalid.
 *
 * This is the subset shared by saved recipes and share links: it intentionally
 * ignores metadata (`id`, timestamps, score) that the caller handles.
 */
export function parseRecipeInput(value: unknown): SavedRecipeInput | null {
	if (!isRecord(value)) return null;

	const { title, description, ingredients, country } = value;
	if (typeof title !== 'string') return null;
	if (description !== undefined && typeof description !== 'string') return null;
	if (!Array.isArray(ingredients) || !ingredients.every(isStoredIngredient)) return null;
	if (country !== null && country !== undefined && typeof country !== 'string') return null;

	return {
		title,
		description: description ?? '',
		ingredients: ingredients.map(normalizeStoredIngredient),
		country: typeof country === 'string' ? country : null
	};
}
