import { describe, it, expect } from 'vitest';
import { buildScoreBreakdown, formatScoreValue } from './scoreDetails';

/** Build a score breakdown, overriding only the tested fields. */
function score(overrides: Partial<Parameters<typeof buildScoreBreakdown>[0]> = {}) {
	return {
		globalEfScore: 0.4,
		normalizedEfScore: 62.0,
		labelsBonus: null,
		epiModifier: null,
		distancesModifier: null,
		seasonalityModifier: null,
		...overrides
	};
}

describe('buildScoreBreakdown', () => {
	it('returns null when the global EF score is missing', () => {
		expect(buildScoreBreakdown(score({ globalEfScore: null }))).toBeNull();
	});

	it('shows only the EF score when no modifier applied', () => {
		expect(buildScoreBreakdown(score())).toBe(
			'Environmental footprint (EF) score: 0.4 (normalized: 62.0)'
		);
	});

	it('includes a positive labels bonus with a forced sign', () => {
		expect(buildScoreBreakdown(score({ labelsBonus: 3 }))).toBe(
			'Environmental footprint (EF) score: 0.4 (normalized: 62.0) /  +3.0 labels bonus'
		);
	});

	it('includes a negative EPI modifier with a forced sign', () => {
		expect(buildScoreBreakdown(score({ epiModifier: -1.5 }))).toBe(
			'Environmental footprint (EF) score: 0.4 (normalized: 62.0) /  -1.5 EPI modifier'
		);
	});

	it('renders distance and seasonality modifiers', () => {
		expect(buildScoreBreakdown(score({ distancesModifier: -0.4, seasonalityModifier: 5 }))).toBe(
			'Environmental footprint (EF) score: 0.4 (normalized: 62.0) /  -0.4 distance modifier /  +5.0 seasonality modifier'
		);
	});

	it('lists every part in order when all apply', () => {
		expect(
			buildScoreBreakdown(
				score({
					labelsBonus: 3,
					epiModifier: -1.5,
					distancesModifier: -0.4,
					seasonalityModifier: 5
				})
			)
		).toBe(
			'Environmental footprint (EF) score: 0.4 (normalized: 62.0) /  +3.0 labels bonus /  -1.5 EPI modifier ' +
				'/  -0.4 distance modifier /  +5.0 seasonality modifier'
		);
	});

	it('omits zero-valued modifiers that were explicitly provided', () => {
		//  A zero modifier is a real value and is still shown (only null is omitted).
		expect(buildScoreBreakdown(score({ labelsBonus: 0 }))).toBe(
			'Environmental footprint (EF) score: 0.4 (normalized: 62.0) /  +0.0 labels bonus'
		);
	});
});

describe('formatScoreValue', () => {
	it('formats with one decimal and no forced sign when unsigned', () => {
		expect(formatScoreValue(45.23, false)).toBe('45.2');
	});

	it('forces the sign for a positive value when signed', () => {
		expect(formatScoreValue(3, true)).toBe('+3.0');
	});

	it('keeps the minus sign for a negative value when signed', () => {
		expect(formatScoreValue(-1.5, true)).toBe('-1.5');
	});
});
