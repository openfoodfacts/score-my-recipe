import { describe, it, expect } from 'vitest';
import { getSummaryWarnings } from './recipeSummaryWarnings';
import type { CodifiedIngredient, Ingredient } from '$lib/types/ingredient';

const APPLE: CodifiedIngredient = { id: 'en:apple', label: 'Apple', isInTaxonomy: true };

/** Build an ingredient with sensible defaults, overriding only the tested fields. */
function ingredient(overrides: Partial<Ingredient> = {}): Ingredient {
	return {
		id: 'i1',
		name: 'apple',
		weight: 100,
		quantityValue: 100,
		quantityUnit: null,
		codifiedIngredient: APPLE,
		labels: [],
		isFreshPlant: false,
		isInSeason: false,
		origin: null,
		...overrides
	};
}

describe('getSummaryWarnings', () => {
	it('returns no warning for a matched ingredient with a positive weight', () => {
		expect(getSummaryWarnings(ingredient(), [])).toEqual([]);
	});

	it('warns about zero quantity for a zero weight', () => {
		expect(getSummaryWarnings(ingredient({ weight: 0 }), [])).toEqual(['zeroQuantity']);
	});

	it('warns about zero quantity for a missing weight', () => {
		expect(getSummaryWarnings(ingredient({ weight: null }), [])).toEqual(['zeroQuantity']);
	});

	it('warns "no environmental score" when the id is flagged missing', () => {
		expect(getSummaryWarnings(ingredient({ id: 'i2' }), ['i2'])).toEqual(['noEnvironmentalScore']);
	});

	it('warns "no environmental score" when the ingredient is not matched', () => {
		expect(getSummaryWarnings(ingredient({ codifiedIngredient: null }), [])).toEqual([
			'noEnvironmentalScore'
		]);
	});

	it('shows both warnings when both causes apply', () => {
		const result = getSummaryWarnings(ingredient({ weight: 0, codifiedIngredient: null }), []);
		expect(result).toEqual(['zeroQuantity', 'noEnvironmentalScore']);
	});

	it('shows both warnings when zero weight and flagged missing', () => {
		const result = getSummaryWarnings(ingredient({ id: 'i3', weight: null }), ['i3']);
		expect(result).toEqual(['zeroQuantity', 'noEnvironmentalScore']);
	});
});
