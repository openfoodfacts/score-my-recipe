import { describe, it, expect, beforeEach, afterEach, vi } from 'vitest';
import {
	apiIngredientToIngredient,
	apiIngredientsToIngredients,
	ingredientToGreenScoreInput,
	parseRecipeCsv,
	parseRecipeText,
	computeGreenScore,
	computeEnvironmentalScore,
	shouldRequestDebug,
	EnvironmentalScoreError,
	getOrigins,
	convertToG,
	type RecipeIngredient
} from './recipe';
import { createEmptyIngredient, type Ingredient } from '$lib/types/ingredient';
import type { IngredientsList } from '$lib/types/ingredientsList';

/** Build a fully-populated RecipeIngredient as returned by the parse endpoint. */
function apiIngredient(overrides: Partial<RecipeIngredient> = {}): RecipeIngredient {
	return {
		name: 'Grandma apples',
		codifiedIngredient: { id: 'en:apple', label: 'Apple', isInTaxonomy: true },
		quantityG: 150,
		origins: { id: 'en:france', label: 'France', isInTaxonomy: true },
		labels: [{ id: 'en:organic', label: 'organic', isInTaxonomy: true }],
		...overrides
	};
}

describe('apiIngredientToIngredient', () => {
	it('maps the recipe wording and quantity', () => {
		const result = apiIngredientToIngredient(apiIngredient());
		expect(result.name).toBe('Grandma apples');
		expect(result.weight).toBe(150);
	});

	it('generates a new ingredient id', () => {
		const result = apiIngredientToIngredient(apiIngredient());
		expect(result.id).toMatch(/^ingredient-/);
		expect(result.id).not.toBe('en:apple');
	});

	it('maps the codified ingredient to a taxonomy item', () => {
		expect(apiIngredientToIngredient(apiIngredient()).codifiedIngredient).toEqual({
			id: 'en:apple',
			label: 'Apple',
			isInTaxonomy: true
		});
	});

	it('keeps the name and no match when the backend found no codified ingredient', () => {
		const result = apiIngredientToIngredient(apiIngredient({ codifiedIngredient: null }));
		expect(result.name).toBe('Grandma apples');
		expect(result.codifiedIngredient).toBeNull();
	});

	it('maps origins to a single origin (or null)', () => {
		expect(apiIngredientToIngredient(apiIngredient()).origin).toEqual({
			id: 'en:france',
			label: 'France',
			isInTaxonomy: true
		});
		expect(apiIngredientToIngredient(apiIngredient({ origins: null })).origin).toBeNull();
	});

	it('defaults labels to an empty array when absent', () => {
		expect(apiIngredientToIngredient(apiIngredient({ labels: null })).labels).toEqual([]);
	});

	it('defaults weight to null when quantityG is absent', () => {
		expect(apiIngredientToIngredient(apiIngredient({ quantityG: null })).weight).toBeNull();
	});

	it('keeps a zero quantity as zero (not null)', () => {
		expect(apiIngredientToIngredient(apiIngredient({ quantityG: 0 })).weight).toBe(0);
	});

	it('initializes isFreshPlant and isInSeason to false', () => {
		const result = apiIngredientToIngredient(apiIngredient());
		expect(result.isFreshPlant).toBe(false);
		expect(result.isInSeason).toBe(false);
	});
});

describe('apiIngredientsToIngredients', () => {
	it('maps each api ingredient and preserves order', () => {
		const result = apiIngredientsToIngredients([
			apiIngredient({
				name: 'pommes',
				codifiedIngredient: { id: 'en:apple', label: 'Apple', isInTaxonomy: true }
			}),
			apiIngredient({
				name: 'farine',
				codifiedIngredient: { id: 'en:wheat-flour', label: 'Wheat flour', isInTaxonomy: true }
			})
		]);
		expect(result).toHaveLength(2);
		expect(result.map((i) => i.name)).toEqual(['pommes', 'farine']);
		expect(result.map((i) => i.codifiedIngredient?.id)).toEqual(['en:apple', 'en:wheat-flour']);
		// Each gets a distinct generated id.
		expect(result[0].id).not.toBe(result[1].id);
	});

	it('returns an empty list for no ingredients', () => {
		expect(apiIngredientsToIngredients([])).toEqual([]);
	});
});

describe('ingredientToGreenScoreInput', () => {
	/** Build a frontend Ingredient. */
	function ingredient(overrides: Partial<Ingredient> = {}): Ingredient {
		return {
			id: 'i1',
			name: 'apple',
			weight: 150,
			codifiedIngredient: { id: 'en:apple', label: 'Apple', isInTaxonomy: true },
			labels: [{ id: 'en:organic', label: 'organic', isInTaxonomy: true }],
			isFreshPlant: false,
			isInSeason: false,
			origin: { id: 'en:france', label: 'France', isInTaxonomy: true },
			...overrides
		};
	}

	it('maps all fields through to the API payload', () => {
		expect(ingredientToGreenScoreInput(ingredient())).toEqual({
			id: 'i1',
			name: 'apple',
			weight: 150,
			codifiedIngredient: { id: 'en:apple', label: 'Apple', isInTaxonomy: true },
			labels: [{ id: 'en:organic', label: 'organic', isInTaxonomy: true }],
			isFreshPlant: false,
			isInSeason: false,
			origin: { id: 'en:france', label: 'France', isInTaxonomy: true }
		});
	});

	it('keeps the codifiedIngredient when present', () => {
		const codified = { id: 'en:apple', label: 'Apple', isInTaxonomy: true };
		expect(
			ingredientToGreenScoreInput(ingredient({ codifiedIngredient: codified })).codifiedIngredient
		).toBe(codified);
	});

	it('sends a null match when the ingredient is not matched', () => {
		const payload = ingredientToGreenScoreInput(
			ingredient({ codifiedIngredient: null, name: 'custom thing' })
		);
		// The name is kept as the recipe's wording, but no free-text item is
		// passed off as a match: the backend flags the ingredient instead.
		expect(payload.name).toBe('custom thing');
		expect(payload.codifiedIngredient).toBeNull();
	});

	it("defaults a null weight to 0 to satisfy the API's non-null weight schema", () => {
		expect(ingredientToGreenScoreInput(ingredient({ weight: null })).weight).toBe(0);
	});

	it('preserves an explicit zero weight', () => {
		expect(ingredientToGreenScoreInput(ingredient({ weight: 0 })).weight).toBe(0);
	});

	it('passes labels and origin through by reference', () => {
		const labels = [{ id: 'en:organic', label: 'organic', isInTaxonomy: true }];
		const origin = { id: 'en:france', label: 'France', isInTaxonomy: true };
		const result = ingredientToGreenScoreInput(ingredient({ labels, origin }));
		expect(result.labels).toBe(labels);
		expect(result.origin).toBe(origin);
	});
});

// ---------------------------------------------------------------------------
// Fetcher tests: parseRecipeText, computeGreenScore, getOrigins
// ---------------------------------------------------------------------------

/** Build a non-empty frontend Ingredient suitable for the green-score payload. */
function namedIngredient(
	id: string,
	name: string,
	overrides: Partial<Ingredient> = {}
): Ingredient {
	return {
		id,
		name,
		weight: 100,
		codifiedIngredient: { id: `en:${name}`, label: name, isInTaxonomy: true },
		labels: [],
		isFreshPlant: false,
		isInSeason: false,
		origin: null,
		...overrides
	};
}

/** Minimal fetch Response stub for successful requests. */
function okResponse(body: unknown) {
	return {
		ok: true,
		status: 200,
		statusText: 'OK',
		json: async () => body
	};
}

/** Minimal fetch Response stub for error responses. */
function errorResponse(status: number, statusText: string) {
	return {
		ok: false,
		status,
		statusText
	};
}

/** Error response stub whose body carries a translated API ``detail``. */
function detailErrorResponse(status: number, statusText: string, detail: string) {
	return {
		...errorResponse(status, statusText),
		json: async () => ({ detail })
	};
}

describe('parseRecipeText', () => {
	beforeEach(() => {
		vi.stubGlobal('fetch', vi.fn());
	});
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('sends a POST with text and lang as the JSON body', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ ingredients: [] }) as Response);

		await parseRecipeText('200g apple', 'fr');

		expect(fetchMock).toHaveBeenCalledTimes(1);
		const [url, init] = fetchMock.mock.calls[0];
		expect(url).toContain('/v1/parse_text');
		expect(init?.method).toBe('POST');
		expect(init?.headers).toEqual({ 'Content-Type': 'application/json' });
		expect(JSON.parse(init?.body as string)).toEqual({ text: '200g apple', lang: 'fr' });
	});

	it('returns the parsed ingredients from the response', async () => {
		const parsed = { ingredients: [apiIngredient()] };
		vi.mocked(fetch).mockResolvedValue(okResponse(parsed) as Response);

		const result = await parseRecipeText('apple', 'en');
		expect(result).toEqual(parsed);
	});

	it('throws an Error including status and statusText on a non-ok response', async () => {
		vi.mocked(fetch).mockResolvedValue(errorResponse(422, 'Unprocessable Entity') as Response);

		await expect(parseRecipeText('bad', 'en')).rejects.toThrow('Error 422: Unprocessable Entity');
	});
});

describe('parseRecipeCsv', () => {
	beforeEach(() => {
		vi.stubGlobal('fetch', vi.fn());
	});
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('sends a POST with text, lang and an abort signal', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ ingredients: [], detection: {} }) as Response);
		const controller = new AbortController();

		await parseRecipeCsv('apple\t150', 'fr', controller.signal);

		expect(fetchMock).toHaveBeenCalledTimes(1);
		const [url, init] = fetchMock.mock.calls[0];
		expect(url).toContain('/v1/parse_csv');
		expect(init?.method).toBe('POST');
		expect(init?.headers).toEqual({ 'Content-Type': 'application/json' });
		expect(init?.signal).toBe(controller.signal);
		expect(JSON.parse(init?.body as string)).toEqual({ text: 'apple\t150', lang: 'fr' });
	});

	it('returns the ingredients and detection report', async () => {
		const parsed = {
			ingredients: [apiIngredient()],
			detection: {
				separator: '\t',
				hasHeader: true,
				rowCount: 1,
				sampleSize: 1,
				columns: [],
				warnings: []
			}
		};
		vi.mocked(fetch).mockResolvedValue(okResponse(parsed) as Response);

		await expect(parseRecipeCsv('apple\t150', 'en')).resolves.toEqual(parsed);
	});

	it('throws the translated detail from a 422 response', async () => {
		vi.mocked(fetch).mockResolvedValue(
			detailErrorResponse(422, 'Unprocessable Entity', 'No row contains a quantity.') as Response
		);

		await expect(parseRecipeCsv('bad', 'en')).rejects.toThrow('No row contains a quantity.');
	});

	it('falls back to the status summary when the error body has no detail', async () => {
		vi.mocked(fetch).mockResolvedValue(errorResponse(500, 'Internal Server Error') as Response);

		await expect(parseRecipeCsv('bad', 'en')).rejects.toThrow('Error 500: Internal Server Error');
	});
});

describe('computeGreenScore', () => {
	beforeEach(() => {
		vi.stubGlobal('fetch', vi.fn());
	});
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('returns the green-score response on success', async () => {
		const scoreResponse = {
			numericScore: 76.38,
			letterGrade: 'A',
			missingIngredientIds: []
		};
		vi.mocked(fetch).mockResolvedValue(okResponse(scoreResponse) as Response);

		const result = await computeGreenScore([namedIngredient('i1', 'apple')]);
		expect(result).toEqual(scoreResponse);
	});

	it('filters out empty ingredients before sending them', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		const ingredients: IngredientsList = [namedIngredient('i1', 'apple'), createEmptyIngredient()];
		await computeGreenScore(ingredients);

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.ingredients).toHaveLength(1);
		expect(body.ingredients[0].id).toBe('i1');
	});

	it('sends no ingredients when the list contains only empty lines', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		await computeGreenScore([createEmptyIngredient(), createEmptyIngredient()]);

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.ingredients).toEqual([]);
	});

	it('always sets accountedWeights to "scorable"', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		await computeGreenScore([namedIngredient('i1', 'apple')]);

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.accountedWeights).toBe('scorable');
	});

	it('sends country as null when no country is provided', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		await computeGreenScore([namedIngredient('i1', 'apple')]);

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.country).toBeNull();
	});

	it('sends the country code when provided', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		await computeGreenScore([namedIngredient('i1', 'apple')], { country: 'FR' });

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.country).toBe('FR');
	});

	it('omits lang when not provided (backend default applies)', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		await computeGreenScore([namedIngredient('i1', 'apple')]);

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body).not.toHaveProperty('lang');
	});

	it('sends the lang used to translate the notes', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		await computeGreenScore([namedIngredient('i1', 'apple')], { lang: 'fr' });

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.lang).toBe('fr');
	});

	it('passes the abort signal through to fetch', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ missingIngredientIds: [] }) as Response);

		const controller = new AbortController();
		await computeGreenScore([namedIngredient('i1', 'apple')], { signal: controller.signal });

		expect(fetchMock.mock.calls[0][1]?.signal).toBe(controller.signal);
	});

	it('throws an Error including status and statusText on a non-ok response', async () => {
		vi.mocked(fetch).mockResolvedValue(errorResponse(500, 'Internal Server Error') as Response);

		await expect(computeGreenScore([namedIngredient('i1', 'apple')])).rejects.toThrow(
			'Error 500: Internal Server Error'
		);
	});
});

describe('computeEnvironmentalScore', () => {
	beforeEach(() => {
		vi.stubGlobal('fetch', vi.fn());
	});
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('posts to the fr-impact-score endpoint and returns the response', async () => {
		const fetchMock = vi.mocked(fetch);
		const impactResponse = { ecsPerProduct: 2464.03, ecsPer100gOr100ml: 102.67, ecsPer: '100g' };
		fetchMock.mockResolvedValue(okResponse(impactResponse) as Response);

		const result = await computeEnvironmentalScore([namedIngredient('i1', 'apple')], {
			country: 'FR'
		});

		expect(fetchMock.mock.calls[0][0]).toContain('/v1/fr-impact-score');
		expect(fetchMock.mock.calls[0][1]?.method).toBe('POST');
		expect(result).toEqual(impactResponse);
	});

	it('reuses the green-score ingredient payload (no accountedWeights)', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({}) as Response);

		const ingredients: IngredientsList = [namedIngredient('i1', 'apple'), createEmptyIngredient()];
		await computeEnvironmentalScore(ingredients, { country: 'FR', lang: 'fr' });

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.ingredients).toHaveLength(1);
		expect(body.ingredients[0].id).toBe('i1');
		expect(body.accountedWeights).toBeUndefined();
		expect(body.country).toBe('FR');
		expect(body.lang).toBe('fr');
	});

	it('sends country as null when no country is provided', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({}) as Response);

		await computeEnvironmentalScore([namedIngredient('i1', 'apple')]);

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.country).toBeNull();
	});

	it('sends debug: true when running on localhost', async () => {
		vi.stubGlobal('location', { hostname: 'localhost' });
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({}) as Response);

		await computeEnvironmentalScore([namedIngredient('i1', 'apple')], { country: 'FR' });

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.debug).toBe(true);
	});

	it('omits debug on a non-localhost host', async () => {
		vi.stubGlobal('location', { hostname: 'score-my-recipe.org' });
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({}) as Response);

		await computeEnvironmentalScore([namedIngredient('i1', 'apple')], { country: 'FR' });

		const body = JSON.parse(fetchMock.mock.calls[0][1]?.body as string);
		expect(body.debug).toBeUndefined();
	});

	it('passes the abort signal through to fetch', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({}) as Response);

		const controller = new AbortController();
		await computeEnvironmentalScore([namedIngredient('i1', 'apple')], {
			signal: controller.signal
		});

		expect(fetchMock.mock.calls[0][1]?.signal).toBe(controller.signal);
	});

	it('throws an EnvironmentalScoreError with status and detail on a non-ok response', async () => {
		vi.mocked(fetch).mockResolvedValue(
			detailErrorResponse(422, 'Unprocessable Entity', 'could not compute: too_little') as Response
		);

		const promise = computeEnvironmentalScore([namedIngredient('i1', 'apple')], {
			country: 'FR'
		});
		await expect(promise).rejects.toBeInstanceOf(EnvironmentalScoreError);
		await expect(promise).rejects.toMatchObject({
			status: 422,
			detail: 'could not compute: too_little'
		});
	});

	it('keeps a null detail when the error body has none', async () => {
		vi.mocked(fetch).mockResolvedValue(errorResponse(502, 'Bad Gateway') as Response);

		const promise = computeEnvironmentalScore([namedIngredient('i1', 'apple')], {
			country: 'FR'
		});
		await expect(promise).rejects.toMatchObject({ status: 502, detail: null });
	});
});

describe('shouldRequestDebug', () => {
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it.each(['localhost', 'foo.localhost'])('is true on %s', (hostname) => {
		vi.stubGlobal('location', { hostname });
		expect(shouldRequestDebug()).toBe(true);
	});

	it.each(['score-my-recipe.org', 'world.openfoodfacts.net', 'notlocalhost'])(
		'is false on %s',
		(hostname) => {
			vi.stubGlobal('location', { hostname });
			expect(shouldRequestDebug()).toBe(false);
		}
	);

	it('is false when there is no location (server side)', () => {
		vi.stubGlobal('location', undefined);
		expect(shouldRequestDebug()).toBe(false);
	});
});

describe('getOrigins', () => {
	beforeEach(() => {
		vi.stubGlobal('fetch', vi.fn());
	});
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('returns the origins array from the response', async () => {
		const origins = [
			{ id: 'en:france', label: 'France' },
			{ id: 'en:spain', label: 'Spain' }
		];
		vi.mocked(fetch).mockResolvedValue(okResponse({ origins }) as Response);

		const result = await getOrigins('en');
		expect(result).toEqual(origins);
	});

	it('encodes the lang parameter in the URL', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ origins: [] }) as Response);

		await getOrigins('en-US');

		expect(fetchMock.mock.calls[0][0]).toContain('/v1/origins?lang=en-US');
	});

	it('URL-encodes special characters in the lang parameter', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ origins: [] }) as Response);

		await getOrigins('zh CN');

		// A space must be percent-encoded as %20.
		expect(fetchMock.mock.calls[0][0]).toContain('/v1/origins?lang=zh%20CN');
	});

	it('throws an Error including status and statusText on a non-ok response', async () => {
		vi.mocked(fetch).mockResolvedValue(errorResponse(503, 'Service Unavailable') as Response);

		await expect(getOrigins('en')).rejects.toThrow('Error 503: Service Unavailable');
	});
});

describe('convertToG', () => {
	beforeEach(() => {
		vi.stubGlobal('fetch', vi.fn());
	});
	afterEach(() => {
		vi.unstubAllGlobals();
	});

	it('builds the URL with the value and unit query parameters', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ quantityG: 2000 }) as Response);

		await convertToG(2, 'en:kg');

		expect(fetchMock).toHaveBeenCalledTimes(1);
		expect(fetchMock.mock.calls[0][0]).toContain('/v1/convert-quantity');
		expect(fetchMock.mock.calls[0][0]).toContain('value=2');
		expect(fetchMock.mock.calls[0][0]).toContain('unit=en%3Akg');
	});

	it('includes ingredient_id when an ingredient id is provided', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ quantityG: 240 }) as Response);

		await convertToG(250, 'en:millilitre', 'en:water');

		expect(fetchMock.mock.calls[0][0]).toContain('ingredient_id=en%3Awater');
	});

	it('omits ingredient_id when no ingredient id is provided', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ quantityG: 2000 }) as Response);

		await convertToG(2, 'en:kg');

		expect(fetchMock.mock.calls[0][0]).not.toContain('ingredient_id');
	});

	it('omits ingredient_id when the ingredient id is null', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ quantityG: 2000 }) as Response);

		await convertToG(2, 'en:kg', null);

		expect(fetchMock.mock.calls[0][0]).not.toContain('ingredient_id');
	});

	it('passes the abort signal through to fetch', async () => {
		const fetchMock = vi.mocked(fetch);
		fetchMock.mockResolvedValue(okResponse({ quantityG: 2000 }) as Response);

		const controller = new AbortController();
		await convertToG(2, 'en:kg', undefined, controller.signal);

		expect(fetchMock.mock.calls[0][1]?.signal).toBe(controller.signal);
	});

	it('returns the quantityG from the response', async () => {
		vi.mocked(fetch).mockResolvedValue(okResponse({ quantityG: 1500 }) as Response);

		await expect(convertToG(1.5, 'en:kg')).resolves.toBe(1500);
	});

	it('throws an Error including status and statusText on a non-ok response', async () => {
		// 422 is returned when the conversion is not supported (e.g. a volume
		// unit without an ingredient_id, or an ingredient lacking density).
		vi.mocked(fetch).mockResolvedValue(errorResponse(422, 'Unprocessable Entity') as Response);

		await expect(convertToG(250, 'en:millilitre')).rejects.toThrow(
			'Error 422: Unprocessable Entity'
		);
	});
});
