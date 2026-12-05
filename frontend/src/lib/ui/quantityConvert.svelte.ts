/**
 * @fileoverview Reactive quantity-convert and compatible-units logic.
 *
 * Extracted from IngredientLine.svelte to keep the component focused on
 * layout and presentation.
 *
 * Both factory functions must be called during component initialization
 * (they register ``$effect`` runes). In Svelte 5, ``$effect`` and ``$state``
 * are usable in ``.svelte.ts`` modules — the runes are scoped to the
 * function call, not the module, so each ingredient line gets its own
 * independent state.
 *
 * @see https://svelte.dev/docs/svelte/$state  — runes in .svelte.ts modules
 * @see https://svelte.dev/docs/svelte/$effect — cleanup via returned function
 */
import { isIngredientEmpty, type Ingredient, type TaxonomyItem } from '$lib/types/ingredient';
import { convertToG } from '$lib/api/recipe';
import { getCompatibleUnits, getLocaleKey } from '$lib/api/taxonomy';
import { GRAM_UNIT_ID, isGramUnit, unitToApiString } from '$lib/api/units';

/** Debounce delay (ms) before firing the convert-quantity API call. */
const CONVERT_DELAY = 400;

/**
 * Owns the convert lifecycle for a single ingredient's
 * quantity→grams conversion.
 *
 * Keeps the last converted ``(value, unit, ingredient_id)`` as a lightweight
 * guard to skip redundant API calls, debounces API calls on value/unit/
 * ingredient changes (except the gram unit, which is an identity), and aborts
 * superseded requests.
 *
 * The returned object exposes reactive getters that the component can read
 * in its template for the loading/error UI.  Reactivity is preserved
 * through the getters: reading them inside a template or ``$derived``
 * tracks the underlying ``$state`` signals.
 *
 * @param ingredient - The bindable ingredient object (mutated in place).
 * @returns Reactive getters for ``isConverting`` and ``convertError``.
 */
export function createQuantityConvert(ingredient: Ingredient) {
	// --- Last-converted guard ------------------------------------------------
	// The last (value, unit, ingredient_id) that was converted (or handled
	// locally). Initialized from the parsed ingredient so the first render
	// preserves the parser's quantity_g without an unnecessary API call.
	// Updated after each successful convert (and by the gram-unit local effect
	// and the null-quantity shortcut below).
	let lastValue = $state<number | null>(ingredient.quantityValue);
	let lastUnit = $state<string | null>(unitToApiString(ingredient.quantityUnit));
	let lastIngredientId = $state<string | null>(ingredient.codifiedIngredient?.id ?? null);

	// --- Convert state -------------------------------------------------------
	let isConverting = $state(false);
	let convertError = $state(false);
	let convertController: AbortController | null = null;
	let convertTimer: ReturnType<typeof setTimeout> | null = null;

	/** Cancel pending work before handling newer quantity inputs or unmounting. */
	function cancelConversion() {
		if (convertTimer !== null) {
			clearTimeout(convertTimer);
			convertTimer = null;
		}
		const controller = convertController;
		convertController = null;
		controller?.abort();
		isConverting = false;
	}

	/**
	 * Keep the grams (weight) in sync with the quantity value when the unit
	 * is the gram unit. This is the only live conversion (no API call): for
	 * the gram unit, grams *are* the quantity value.
	 *
	 * Also updates the last-converted guard so the next non-gram convert
	 * has the correct baseline.
	 */
	$effect(() => {
		// Empty placeholder lines are skipped:
		// writing the weight would make the line count as "non-empty"
		// which in turn would trigger the addition of a new empty line
		// and so one without end.
		if (isIngredientEmpty(ingredient)) return;

		if (isGramUnit(ingredient.quantityUnit)) {
			ingredient.weight = ingredient.quantityValue;
			lastValue = ingredient.quantityValue;
			lastUnit = GRAM_UNIT_ID;
			lastIngredientId = ingredient.codifiedIngredient?.id ?? null;
		}
	});

	/**
	 * Debounced convert-quantity effect.
	 *
	 * Fires when the user changes the quantity value, the unit, or the
	 * codified ingredient (except for the gram unit, handled by the local
	 * effect above). Skips when the current values match the last-converted
	 * state (nothing to convert). When the quantity is cleared (null), sets
	 * grams to 0 immediately without an API call.
	 */
	$effect(() => {
		const currentValue = ingredient.quantityValue;
		const currentUnit = ingredient.quantityUnit;
		const currentUnitStr = unitToApiString(currentUnit);
		const currentIngredientId = ingredient.codifiedIngredient?.id ?? null;

		// The old response no longer belongs to the current inputs, even if
		// there is no replacement request (cleared quantity or grams).
		cancelConversion();

		// Empty placeholder lines are skipped:
		// writing the weight would make the line count as "non-empty"
		// which in turn would trigger the addition of a new empty line
		// and so one without end.
		if (isIngredientEmpty(ingredient)) return;

		// Skip the gram-unit shortcut (handled by the local $effect above)
		if (isGramUnit(currentUnit)) {
			convertError = false;
			return;
		}

		// Cleared quantity: skip the API call, set grams to null
		if (currentValue == null || currentUnitStr == null) {
			ingredient.weight = null;
			lastValue = currentValue;
			lastUnit = currentUnitStr;
			lastIngredientId = currentIngredientId;
			convertError = false;
			return;
		}

		// Skip if nothing changed from the last-converted state
		if (
			currentValue === lastValue &&
			currentUnitStr === lastUnit &&
			currentIngredientId === lastIngredientId
		)
			return;

		// Debounce the conversion
		convertTimer = setTimeout(() => {
			convertTimer = null;
			void doConvert();
		}, CONVERT_DELAY);
	});

	/**
	 * Perform the convert-quantity API call.
	 *
	 * Sends the current value, unit and ingredient ID to the convert-to-g endpoint.
	 * If the request is still current, success updates grams and the conversion guard;
	 * errors clear grams and show the error indicator.
	 */
	async function doConvert() {
		const value = ingredient.quantityValue ?? 0;
		const unit = unitToApiString(ingredient.quantityUnit);
		const ingredientId = ingredient.codifiedIngredient?.id ?? null;

		// No unit selected: nothing to convert (the $effect guards this,
		// but be defensive against a race between the timer and a unit clear).
		if (unit === null) return;

		// Guard: nothing to convert
		if (value === lastValue && unit === lastUnit && ingredientId === lastIngredientId) return;

		const controller = new AbortController();
		convertController = controller;
		isConverting = true;
		convertError = false;

		try {
			const quantityG = await convertToG(value, unit, ingredientId, controller.signal);

			// Only apply if this is still the latest request
			if (convertController !== controller) return;

			ingredient.weight = quantityG;
			lastValue = value;
			lastUnit = unit;
			lastIngredientId = ingredientId;
			convertError = false;
		} catch (e) {
			if (e instanceof DOMException && e.name === 'AbortError') return;
			// Only set error if this is still the latest request
			if (convertController !== controller) return;
			convertError = true;
			ingredient.weight = null; // unknown grams value
		} finally {
			if (convertController === controller) {
				convertController = null;
				isConverting = false;
			}
		}
	}

	// Clean up pending timers and in-flight requests on component destroy.
	// This $effect has no tracked dependencies, so it runs once on mount
	// and the returned cleanup function fires on destroy.
	$effect(() => cancelConversion);

	return {
		get isConverting() {
			return isConverting;
		},
		get convertError() {
			return convertError;
		}
	};
}

/**
 * Owns the compatible-units list for a single ingredient.
 *
 * Whenever the ingredient's codified ingredient changes, fetches the list of
 * compatible units from the backend (driven by the ingredient's density and
 * average_weight_per_unit properties). Falls back to null (all units) when no
 * ingredient id is available or the fetch fails, so the user is never stuck
 * with an empty dropdown.
 *
 * @param ingredient - The bindable ingredient object.
 * @returns A reactive getter for ``compatibleUnits``.
 */
export function createCompatibleUnits(ingredient: Ingredient) {
	// The filtered list of units compatible with the current ingredient.
	// When null, the Tags component falls back to fetching all units.
	let compatibleUnits = $state<TaxonomyItem[] | null>(null);

	// AbortController for the in-flight compatible-units request.
	// to handle concurrency with edits
	let compatibleUnitsController: AbortController | null = null;

	/**
	 * Fetch the compatible units list from the backend and upda	te the state.
	 *
	 * Handles concurrency with edits
	 *
	 * error (including abort),
	 * falls back to null (all units) so the user is not stuck with an
	 * empty dropdown.
	 */
	async function fetchCompatibleUnits(ingredientId: string) {
		// Abort any in-flight request
		compatibleUnitsController?.abort();

		const controller = new AbortController();
		compatibleUnitsController = controller;

		try {
			const units = await getCompatibleUnits(getLocaleKey(), ingredientId, controller.signal);

			// Only apply if this is still the latest request
			if (compatibleUnitsController !== controller) return;

			compatibleUnits = units;
		} catch (e) {
			// Ignore aborts — the request was superseded or invalidated.
			if (e instanceof DOMException && e.name === 'AbortError') return;
			console.error('Failed to fetch compatible units', e);
			// Only apply the fallback if this is still the latest request.
			if (compatibleUnitsController !== controller) return;
			compatibleUnits = null;
		} finally {
			if (compatibleUnitsController === controller) {
				compatibleUnitsController = null;
			}
		}
	}

	/**
	 * Fetch compatible units whenever the codified ingredient changes.
	 * Falls back to null (all units) when no ingredient id is available,
	 * and aborts any pending request so a late response cannot
	 * repopulate the list after the ingredient is cleared.
	 */
	$effect(() => {
		// codifiedIngredient?.id is string | null | undefined; normalize to string | null
		const codifiedId = ingredient.codifiedIngredient?.id ?? null;

		if (codifiedId === null) {
			// Invalidate any in-flight request so a stale response
			// cannot repopulate units after the ingredient is cleared.
			compatibleUnitsController?.abort();
			compatibleUnitsController = null;
			compatibleUnits = null;
			return;
		}

		// Fetch compatible units (async — the state updates when the fetch completes)
		void fetchCompatibleUnits(codifiedId);
	});

	// Clean up in-flight requests on component destroy.
	// This $effect has no tracked dependencies, so it runs once on mount
	// and the returned cleanup function fires on destroy.
	$effect(() => {
		return () => {
			compatibleUnitsController?.abort();
		};
	});

	return {
		get compatibleUnits() {
			return compatibleUnits;
		}
	};
}
