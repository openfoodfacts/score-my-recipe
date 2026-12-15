/**
 * Explanation of how the green-score was computed.
 *
 * The backend returns the raw global EF score and each bonus/modifier
 * (`labelsBonus`, `epiModifier`, `distancesModifier`, `seasonalityModifier`)
 * separately. This module turns them into a single human-readable sentence
 * shown under the score, e.g.:
 *   "Environmental footprint (EF) score: 45.2 +3.0 labels bonus -1.5 EPI modifier"
 *
 * Values that are null (not applied) are omitted, so the sentence only mentions
 * the parts that actually contributed.
 */
import { unwrapFunctionStore } from 'svelte-i18n';
import { _, getLocale } from '$lib/i18n';
import type { GreenScoreResponse } from '$lib/api/recipe';

/**
 * `$_` is a function store: calling it directly only works inside a Svelte
 * component (compiler magic). Outside, `unwrapFunctionStore` gives a plain
 * function that forwards to the current formatter.
 * See https://github.com/kaisermann/svelte-i18n/blob/main/docs/Methods.md#unwrapfunctionstore
 */
const format = unwrapFunctionStore(_);

/**
 * Format a score value with one decimal, using the current UI locale
 * (so French shows a comma, English a dot).
 *
 * @param value - The value to format.
 * @param signed - When true, always show the sign (e.g. "+3.0", "-1.5"),
 *   so a bonus can be told apart from a malus. Unsigned values keep their own sign.
 * @returns The formatted number as a string.
 */
export function formatScoreValue(value: number, signed: boolean): string {
	return new Intl.NumberFormat(getLocale(), {
		minimumFractionDigits: 1,
		maximumFractionDigits: 1,
		signDisplay: signed ? 'always' : 'auto'
	}).format(value);
}

/** The subset of a green-score response used to build the sentence. */
type ScoreBreakdown = Pick<
	GreenScoreResponse,
	| 'globalEfScore'
	| 'normalizedEfScore'
	| 'labelsBonus'
	| 'epiModifier'
	| 'distancesModifier'
	| 'seasonalityModifier'
>;

/**
 * Build the sentence explaining the green-score computation.
 *
 * Parts with a null value are omitted. The sentence is only meaningful when
 * there is a global EF score; otherwise `null` is returned and the caller
 * should hide the details section.
 *
 * @param score - The green-score response (or its relevant fields).
 * @returns The sentence, or null when `globalEfScore` is null.
 */
export function buildScoreBreakdown(score: ScoreBreakdown): string | null {
	if (score.globalEfScore == null) {
		return null;
	}

	let sentence = format('recipe.score_details.summary', {
		values: {
			ef: formatScoreValue(score.globalEfScore, false),
			normalized: formatScoreValue(score.normalizedEfScore ?? 0, false)
		}
	});

	// Each part is only appended when it actually applied (non-null value).
	const parts: [number | null | undefined, string][] = [
		[score.labelsBonus, 'recipe.score_details.labels_bonus'],
		[score.epiModifier, 'recipe.score_details.epi_modifier'],
		[score.distancesModifier, 'recipe.score_details.distance_modifier'],
		[score.seasonalityModifier, 'recipe.score_details.seasonality_modifier']
	];
	for (const [value, key] of parts) {
		if (value == null) continue;
		sentence += ' / ' + format(key, { values: { value: formatScoreValue(value, true) } });
	}

	return sentence;
}
