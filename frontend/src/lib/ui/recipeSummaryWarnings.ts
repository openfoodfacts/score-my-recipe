/**
 * Warning logic for the recipe summary table.
 *
 * A row can be absent from the green-score for two independent reasons:
 * - its quantity is zero (or not computed yet), so there is nothing to score;
 * - it has no environmental score: either the backend could not match it
 *   (`missingIngredientIds`, from the last computed score) or the user has not
 *   matched it to a taxonomy ingredient yet (`codifiedIngredient` is null).
 *
 * Both can apply at once and are then shown together.
 */
import type { Ingredient } from '$lib/types/ingredient';

/** Kinds of warnings a summary row can carry, mapped to i18n messages by the caller. */
export type SummaryWarning = 'zeroQuantity' | 'noEnvironmentalScore';

/**
 * Whether an ingredient has a zero (or not-yet-computed) quantity.
 *
 * Mirrors the editor's `isZeroWeight`: a missing weight means the conversion
 * did not run, so the ingredient cannot be taken into account either.
 */
function hasZeroQuantity(ingredient: Ingredient): boolean {
	return ingredient.weight === 0 || ingredient.weight == null;
}

/**
 * Whether an ingredient has no environmental score.
 *
 * True when the last computed score flagged it as missing, or when it is not
 * matched to a taxonomy ingredient yet (so it cannot be scored at all).
 */
function hasNoEnvironmentalScore(ingredient: Ingredient, missingIngredientIds: string[]): boolean {
	return missingIngredientIds.includes(ingredient.id) || ingredient.codifiedIngredient === null;
}

/**
 * List the warnings to display for an ingredient, in display order.
 *
 * @param ingredient - The ingredient row.
 * @param missingIngredientIds - Ids flagged as missing by the last computed score
 *   (empty when no fresh score is available).
 * @returns The applicable warnings, `zeroQuantity` first, empty when none.
 */
export function getSummaryWarnings(
	ingredient: Ingredient,
	missingIngredientIds: string[]
): SummaryWarning[] {
	const warnings: SummaryWarning[] = [];
	if (hasZeroQuantity(ingredient)) {
		warnings.push('zeroQuantity');
	}
	if (hasNoEnvironmentalScore(ingredient, missingIngredientIds)) {
		warnings.push('noEnvironmentalScore');
	}
	return warnings;
}
