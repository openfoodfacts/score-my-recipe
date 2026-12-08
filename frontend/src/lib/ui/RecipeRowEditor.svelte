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

  Props:
  - ingredients: The full list of ingredients (bindable, owned by the parent page).
-->
<script lang="ts">
	import { _ } from '$lib/i18n';
	import type { GreenScoreResponse } from '$lib/api/recipe';
	import IngredientLine from './IngredientLine.svelte';
	import IngredientHeaderRow from './IngredientHeaderRow.svelte';
	import { INGREDIENT_GRID_CLASSES } from './ingredientGrid';
	import { removeIngredientFromList, addEmptyIngredientIfNeeded } from '$lib/types/ingredientsList';
	import type { IngredientsList } from '$lib/types/ingredientsList';

	type Props = {
		ingredients: IngredientsList;
		/** Ingredient ids flagged as missing in the last computed green-score. */
		missingIngredientIds?: string[];
		ingredientNotes?: GreenScoreResponse['ingredientsNotes'];
	};

	let { ingredients = $bindable(), missingIngredientIds = [], ingredientNotes }: Props = $props();

	const actionLabel = $derived($_('recipe.action', { default: 'Action' }));

	/** Handle delete of an ingredient by id. */
	function handleIngredientDelete(id: string) {
		ingredients = removeIngredientFromList(ingredients, id);
	}

	/** Ensure a new empty line exists when the last line is no longer empty. */
	function addIngredientLine() {
		ingredients = addEmptyIngredientIfNeeded(ingredients);
	}
</script>

<div
	class="border-base-400 space-y-2 rounded-lg border border-dashed p-2 sm:p-3"
	data-ingredient-table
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
				{missingIngredientIds}
				scoreNotes={ingredientNotes?.[ingredient.id]}
			/>
		{/each}
	</div>
</div>
