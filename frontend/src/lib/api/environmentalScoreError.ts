/**
 * @fileoverview Friendly error messages for the environmental score.
 *
 * The backend reports failures with an HTTP status and a technical ``detail``
 * (e.g. "Error 422: could not compute: ..."). Showing that to a user is not
 * helpful, so this module maps those failures to an i18n message key:
 * - 502: the OFF service that computes the score looks unavailable;
 * - 422 with a "could not compute" detail: not enough information to score;
 * - 422 with a "could not parse ingredients" detail: the recipe could not be
 *   interpreted well enough to score;
 * - anything else: a generic "unavailable" message.
 */

import { EnvironmentalScoreError } from './recipe';

/** The i18n message key describing an environmental-score failure. */
export type EnvironmentalScoreErrorKey =
	| 'recipe.environmental_score_error_unavailable_service'
	| 'recipe.environmental_score_error_not_enough_info'
	| 'recipe.environmental_score_error_cannot_interpret'
	| 'recipe.environmental_score_error_generic';

/**
 * Map an environmental-score failure to the i18n key of a friendly message.
 *
 * @param error - The error thrown by `computeEnvironmentalScore`.
 * @returns The i18n key to display.
 */
export function environmentalScoreErrorKey(error: unknown): EnvironmentalScoreErrorKey {
	if (error instanceof EnvironmentalScoreError) {
		if (error.status === 502) {
			return 'recipe.environmental_score_error_unavailable_service';
		}
		if (error.status === 422 && error.detail) {
			// OFF skipped the computation (e.g. insufficient ingredient coverage).
			if (error.detail.startsWith('could not compute')) {
				return 'recipe.environmental_score_error_not_enough_info';
			}
			// OFF parsed a different number of ingredients than the recipe had.
			if (error.detail.startsWith('could not parse ingredients')) {
				return 'recipe.environmental_score_error_cannot_interpret';
			}
		}
	}
	return 'recipe.environmental_score_error_generic';
}
