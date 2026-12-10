import { describe, it, expect } from 'vitest';
import { environmentalScoreErrorKey } from './environmentalScoreError';
import { EnvironmentalScoreError } from './recipe';

describe('environmentalScoreErrorKey', () => {
	it('maps a 502 to the unavailable-service message', () => {
		expect(environmentalScoreErrorKey(new EnvironmentalScoreError(502, null))).toBe(
			'recipe.environmental_score_error_unavailable_service'
		);
	});

	it('maps a "could not compute" 422 to the not-enough-info message', () => {
		const error = new EnvironmentalScoreError(
			422,
			'could not compute: insufficient_ingredients_coverage'
		);
		expect(environmentalScoreErrorKey(error)).toBe(
			'recipe.environmental_score_error_not_enough_info'
		);
	});

	it('maps a "could not parse ingredients" 422 to the cannot-interpret message', () => {
		const error = new EnvironmentalScoreError(
			422,
			'could not parse ingredients: expected 4 ingredients, got 2'
		);
		expect(environmentalScoreErrorKey(error)).toBe(
			'recipe.environmental_score_error_cannot_interpret'
		);
	});

	it('falls back to the generic message for other 422 details', () => {
		expect(environmentalScoreErrorKey(new EnvironmentalScoreError(422, 'country rejected'))).toBe(
			'recipe.environmental_score_error_generic'
		);
	});

	it('falls back to the generic message for a 422 without detail', () => {
		expect(environmentalScoreErrorKey(new EnvironmentalScoreError(422, null))).toBe(
			'recipe.environmental_score_error_generic'
		);
	});

	it('falls back to the generic message for non-EnvironmentalScoreError errors', () => {
		expect(environmentalScoreErrorKey(new Error('boom'))).toBe(
			'recipe.environmental_score_error_generic'
		);
	});
});
