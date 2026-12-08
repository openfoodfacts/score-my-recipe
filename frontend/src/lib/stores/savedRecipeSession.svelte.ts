/**
 * @fileoverview Session for the saved recipe currently open in the score editor.
 *
 * Reads the `?recipe=<id>` query parameter, loads the recipe from localStorage
 * and applies it through callbacks provided by the page. It also keeps the
 * saved recipe's id and title, which the save action uses to offer "Save as
 * new" and to warn about duplicate titles.
 *
 * It also handles the stateless `?shared=<payload>` link: the payload is decoded
 * into a recipe and loaded as an unsaved draft (no localStorage id), and the
 * query is stripped from the URL so a refresh does not try to re-open it. A
 * `shared` link takes precedence over `recipe`.
 *
 * Must be called during component initialization (it registers an `$effect`).
 * @see https://svelte.dev/docs/svelte/$state — runes in `.svelte.ts` modules
 */
import { tick, untrack } from 'svelte';
import { replaceState } from '$app/navigation';
import { page } from '$app/state';
import type { SavedRecipe, SavedRecipeInput } from '$lib/types/savedRecipe';
import { savedRecipes } from '$lib/stores/savedRecipes.svelte';
import { getSavedRecipe } from '$lib/storage/savedRecipes';
import { SHARED_RECIPE_PARAM, decodeSharedRecipe } from '$lib/share/sharedRecipe';

export type SavedRecipeSessionOptions = {
	/** Apply a stored or shared recipe to the editor and request a fresh score. */
	onRecipeLoaded: (recipe: SavedRecipeInput) => void;
	/** Reset the editor to a blank draft. */
	onBlankDraft: () => void;
};

/**
 * Track the saved recipe selected through the URL.
 *
 * The returned getters stay reactive when read in templates or `$derived`.
 *
 * @param options - Callbacks that apply a loaded recipe or a blank draft to the
 *   editor state owned by the page.
 * @returns Reactive getters plus a `markSaved` helper for the save action.
 */
export function createSavedRecipeSession(options: SavedRecipeSessionOptions) {
	const initialRecipeId = page.url.searchParams.get('recipe');
	const initialShared = page.url.searchParams.get(SHARED_RECIPE_PARAM);

	/** Id of the recipe being edited, or null for an unsaved draft. */
	let savedRecipeId = $state<string | null>(null);

	/** Title of the opened saved recipe, used to detect edits in the dialog. */
	let savedRecipeTitle = $state<string | null>(null);

	/** Whether a URL-requested recipe is currently being restored. */
	let isLoading = $state(initialRecipeId !== null || initialShared !== null);

	/** Whether the URL pointed to a recipe that no longer exists. */
	let missingRecipe = $state(false);

	/** Whether the URL carried a `shared` payload that could not be decoded. */
	let sharedRecipeInvalid = $state(false);

	// React to `?shared=<payload>` and `?recipe=<id>` both on first load and when
	// the query changes without remounting the route. A shared link is
	// self-contained, so it wins over a local id. The id is also written back
	// after saving a new draft.
	$effect(() => {
		const sharedParam = page.url.searchParams.get(SHARED_RECIPE_PARAM);
		const recipeId = page.url.searchParams.get('recipe');
		// Ensure the store is ready even on a direct page load; calling init()
		// repeatedly is a no-op.
		savedRecipes.init();

		// Only the URL is a dependency: the callbacks and the current id must not
		// re-trigger this effect (saving changes the id before the URL is replaced).
		untrack(() => {
			// A shared link is handled whenever the parameter is present. After a
			// successful load we strip it (replaceState below), so the effect re-runs
			// with `sharedParam === null` and simply skips this block.
			if (sharedParam !== null) {
				isLoading = true;
				const shared = decodeSharedRecipe(sharedParam);
				if (!shared) {
					options.onBlankDraft();
					savedRecipeId = null;
					savedRecipeTitle = null;
					missingRecipe = false;
					sharedRecipeInvalid = true;
					isLoading = false;
					// we don't clear the query param, on purpose
					return;
				}

				options.onRecipeLoaded(shared);
				// A shared recipe is an unsaved draft: no local id yet.
				savedRecipeId = null;
				savedRecipeTitle = shared.title;
				missingRecipe = false;
				sharedRecipeInvalid = false;
				isLoading = false;
				// Drop the (potentially huge) payload from the address bar without
				// pushing a history entry, so Back does not return to it.
				// (deferred to tick to have SvelteKit's router initialized)
				void tick().then(() => replaceState(`/score`, {}));
				return;
			}

			if (recipeId === savedRecipeId) return;

			if (!recipeId) {
				if (savedRecipeId !== null) options.onBlankDraft();
				savedRecipeId = null;
				savedRecipeTitle = null;
				missingRecipe = false;
				sharedRecipeInvalid = false;
				isLoading = false;
				return;
			}

			isLoading = true;
			const recipe = getSavedRecipe(recipeId);
			if (!recipe) {
				options.onBlankDraft();
				savedRecipeId = null;
				savedRecipeTitle = null;
				missingRecipe = true;
				sharedRecipeInvalid = false;
				isLoading = false;
				return;
			}

			options.onRecipeLoaded(recipe);
			savedRecipeId = recipe.id;
			savedRecipeTitle = recipe.title;
			missingRecipe = false;
			sharedRecipeInvalid = false;
			isLoading = false;
		});
	});

	/**
	 * Record a recipe that was just saved.
	 *
	 * The editor now represents that recipe, so subsequent saves update it.
	 */
	function markSaved(recipe: SavedRecipe) {
		savedRecipeId = recipe.id;
		savedRecipeTitle = recipe.title;
		missingRecipe = false;
		sharedRecipeInvalid = false;
	}

	return {
		get savedRecipeId() {
			return savedRecipeId;
		},
		get savedRecipeTitle() {
			return savedRecipeTitle;
		},
		get isLoading() {
			return isLoading;
		},
		get missingRecipe() {
			return missingRecipe;
		},
		get sharedRecipeInvalid() {
			return sharedRecipeInvalid;
		},
		markSaved
	};
}
