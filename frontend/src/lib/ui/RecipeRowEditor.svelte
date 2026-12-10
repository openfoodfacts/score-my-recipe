<!--
  RecipeRowEditor.svelte

  Handles the edition of the ingredient rows: it renders one `IngredientLine` per
  ingredient and takes care of deleting a row or adding a new empty line when the
  last one becomes non-empty.

  The ingredients array is bindable so that the shared state stays in the parent
  page (which also uses it to compute the score).

  The rows are laid out as a table-like CSS grid: the header row and every
  `IngredientLine` share `INGREDIENT_GRID_CLASSES` so columns line up across rows
  (see `ingredientGrid.ts`). On mobile the grid degrades to stacked fields.

  On mobile, a long recipe makes it hard to move between ingredients because the
  rows are tall stacked forms. While a field of an ingredient is focused, a pair
  of floating arrows (bottom right) jumps to the previous / next ingredient,
  scrolling its form to the top and focusing its name field.

  Props:
  - ingredients: The full list of ingredients (bindable, owned by the parent page).
-->
<script lang="ts">
	import { _ } from '$lib/i18n';
	import type { GreenScoreResponse } from '$lib/api/recipe';
	import IngredientLine from './IngredientLine.svelte';
	import IngredientHeaderRow from './IngredientHeaderRow.svelte';
	import IngredientNavArrows from './IngredientNavArrows.svelte';
	import { INGREDIENT_GRID_CLASSES } from './ingredientGrid';
	import { removeIngredientFromList, addEmptyIngredientIfNeeded } from '$lib/types/ingredientsList';
	import type { IngredientsList } from '$lib/types/ingredientsList';
	import { focusWithoutScroll, scrollBelowNavbar } from './ingredientNavigation';

	type Props = {
		ingredients: IngredientsList;
		/** Ingredient ids flagged as missing in the last computed green-score. */
		missingIngredientIds?: string[];
		ingredientNotes?: GreenScoreResponse['ingredientsNotes'];
	};

	let { ingredients = $bindable(), missingIngredientIds = [], ingredientNotes }: Props = $props();

	const actionLabel = $derived($_('recipe.action', { default: 'Action' }));

	/** Root of the ingredient table; scopes the DOM lookup to our own rows. */
	let tableEl = $state<HTMLDivElement | null>(null);
	/** Root of the floating nav, so focus landing in its buttons keeps the arrows. */
	let navEl = $state<HTMLElement | null>(null);
	/**
	 * Id of the ingredient whose form currently has focus, or `null` when focus
	 * is outside every ingredient. Drives the visibility of the mobile arrows.
	 */
	let activeId = $state<string | null>(null);

	/** Index of the focused ingredient in the list (-1 when none is active). */
	let activeIndex = $derived(ingredients.findIndex((item) => item.id === activeId));
	/** Whether a previous / next ingredient exists to jump to. */
	let hasPrevious = $derived(activeIndex > 0);
	let hasNext = $derived(activeIndex >= 0 && activeIndex < ingredients.length - 1);

	/** Notify when focus enters an ingredient row (called from `IngredientLine`). */
	function handleRowFocus(id: string) {
		activeId = id;
	}

	/**
	 * Clear the active ingredient when focus leaves every ingredient.
	 *
	 * Checks the new focus target rather than the removed one: with `focusout`,
	 * `relatedTarget` is where focus is going, so moving between fields of the
	 * same ingredient, or between the table and the nav, keeps the arrows.
	 *
	 * Bound on both roots (table and nav) since `focusout` does not bubble
	 * across siblings: leaving the nav into the page must also clear `activeId`.
	 */
	function handleFocusOut(event: FocusEvent) {
		const next = event.relatedTarget as Node | null;
		if (next && (tableEl?.contains(next) || navEl?.contains(next))) return;
		activeId = null;
	}

	/**
	 * Jump to the ingredient at `index`: scroll its form top below the sticky
	 * navbar and focus its name field.
	 *
	 * The rows are `display: contents`, so we act on the row's first rendered
	 * element. The scroll maths live in `ingredientNavigation.ts`.
	 */
	function jumpToIngredient(index: number) {
		const target = ingredients[index];
		if (!target) return;
		const row = tableEl?.querySelector<HTMLElement>(
			`[data-ingredient-id="${CSS.escape(target.id)}"]`
		);
		if (row?.firstElementChild) scrollBelowNavbar(row.firstElementChild);
		focusWithoutScroll(document.getElementById(`ingredient-name-${target.id}`));
	}

	/** Handle delete of an ingredient by id. */
	function handleIngredientDelete(id: string) {
		ingredients = removeIngredientFromList(ingredients, id);
		if (activeId === id) activeId = null;
	}

	/** Ensure a new empty line exists when the last line is no longer empty. */
	function addIngredientLine() {
		ingredients = addEmptyIngredientIfNeeded(ingredients);
	}

	// `focusout` does not fire when the focused element is removed from the DOM
	// (e.g. a row deleted), so also drop the active ingredient if it disappeared.
	$effect(() => {
		if (activeId && !ingredients.some((item) => item.id === activeId)) {
			activeId = null;
		}
	});
</script>

<div
	bind:this={tableEl}
	class="border-base-400 space-y-2 rounded-lg border border-dashed p-2 sm:p-3"
	data-ingredient-table
	onfocusout={handleFocusOut}
>
	<IngredientHeaderRow {actionLabel} />
	<!-- Each row is `display: contents`, so a per-row border cannot be drawn on
	     the row box. Instead each cell of a non-first row carries a top border
	     (driven by `isFirstItem` in `IngredientLine`), which visually joins into
	     a single separator line. It only applies from `lg` up: on mobile the
	     stacked fields already read as distinct blocks. -->
	<div class={INGREDIENT_GRID_CLASSES}>
		{#each ingredients as ingredient, index (ingredient.id)}
			<IngredientLine
				bind:ingredient={ingredients[index]}
				isLastItem={index === ingredients.length - 1}
				isFirstItem={index === 0}
				onDelete={handleIngredientDelete}
				onNotEmpty={addIngredientLine}
				onFocus={handleRowFocus}
				{missingIngredientIds}
				scoreNotes={ingredientNotes?.[ingredient.id]}
			/>
		{/each}
	</div>
</div>

<!-- Mobile-only previous / next ingredient navigation, shown while an
     ingredient is focused. -->
{#if activeId}
	<IngredientNavArrows
		bind:element={navEl}
		canGoPrevious={hasPrevious}
		canGoNext={hasNext}
		onFocusOut={handleFocusOut}
		onPrevious={() => jumpToIngredient(activeIndex - 1)}
		onNext={() => jumpToIngredient(activeIndex + 1)}
	/>
{/if}
