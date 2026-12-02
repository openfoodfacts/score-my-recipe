<!--
  RecipeSummary.svelte

  Read-only summary of the recipe, shown in the left half of the top band of
  the score page: title, description, and a table listing one line per
  non-empty ingredient with its weight and its qualifiers (origin, labels and,
  for fresh plants, seasonality).

  It is driven entirely by the editor state (not by the score response), so it
  updates live as the user types and never depends on a score being available.

  Props:
  - title: The recipe title (empty when not set yet).
  - description: The recipe description (empty when not set yet).
  - ingredients: The full editor ingredient list, including the trailing empty
    placeholder line; empty lines are filtered out here.
-->
<script lang="ts">
	import { _ } from '$lib/i18n';
	import IconMaterialSymbolsSunnyOutline from '@iconify-svelte/material-symbols/sunny-outline';
	import IconMaterialSymbolsCloudOutline from '@iconify-svelte/material-symbols/cloud-outline';
	import type { Ingredient, TaxonomyItem } from '$lib/types/ingredient';
	import type { IngredientsList } from '$lib/types/ingredientsList';
	import { isIngredientNotEmpty } from '$lib/types/ingredient';

	type Props = {
		title?: string;
		description?: string;
		ingredients?: IngredientsList;
	};

	let { title = '', description = '', ingredients = [] }: Props = $props();

	/**
	 * Sentinel unit id used for countable ingredients (e.g. "1 egg"):
	 * see ITEM_UNIT in the backend `api/types.py`.
	 */
	const ITEM_UNIT_ID = 'item';

	/**
	 * Build the label shown next to a quantity's unit.
	 *
	 * The "item" sentinel has no meaningful label, so it renders as a
	 * localized singular/plural word; every other unit renders as its label.
	 *
	 * Note: the backend currently returns a single localized label per unit
	 * (the requested-language label, falling back to "xx"). Preferring the
	 * neutral "xx" label when present (e.g. "g" rather than "gramme") needs
	 * `v1/units` to also expose the "xx" label — a later API change.
	 *
	 * @param unit - The unit stored on the ingredient.
	 * @param value - The quantity value, used to pick item vs items.
	 * @returns The label to display after the value.
	 */
	function unitDisplayLabel(unit: TaxonomyItem, value: number): string {
		if (unit.id === ITEM_UNIT_ID) {
			return value === 1
				? $_('recipe.summary_table.item', { default: 'item' })
				: $_('recipe.summary_table.items', { default: 'items' });
		}
		return unit.label;
	}

	/** Non-empty ingredients, in editor order. */
	let rows = $derived(ingredients.filter(isIngredientNotEmpty));

	/**
	 * Format an ingredient's weight for the table.
	 *
	 * Prefers the quantity as the user entered it (`value` + unit label),
	 * since that reads most naturally. Falls back to the computed grams when no
	 * unit is set, and to a dash when nothing is available.
	 *
	 * @param ingredient - The ingredient to format.
	 * @returns A short human-readable weight, or the "none" dash.
	 */
	function formatWeight(ingredient: Ingredient): string {
		const value = ingredient.quantityValue;
		const unit = ingredient.quantityUnit;
		if (value != null && unit) {
			return `${value} ${unitDisplayLabel(unit, value)}`;
		}
		if (ingredient.weight != null) {
			return `${ingredient.weight} g`;
		}
		return $_('recipe.summary_table.none', { default: '—' });
	}

	/** Whether an ingredient has any qualifier to show. */
	function hasQualifiers(ingredient: Ingredient): boolean {
		return (
			ingredient.origin !== null ||
			ingredient.labels.length > 0 ||
			(ingredient.isFreshPlant && true)
		);
	}
</script>

<div class="bg-base-200 rounded-lg p-4">
	<h2 class="text-2xl font-bold break-words">
		{title.trim() || $_('recipe.summary_table.untitled', { default: 'Untitled recipe' })}
	</h2>
	<p class="text-base-content/70 mt-1 text-sm whitespace-pre-line">
		{description.trim() || $_('recipe.summary_table.no_description', { default: 'No description' })}
	</p>

	<div class="mt-4 overflow-x-auto">
		<table class="table-sm table">
			<thead>
				<tr>
					<th>{$_('recipe.summary_table.ingredient', { default: 'Ingredient' })}</th>
					<th>{$_('recipe.summary_table.weight', { default: 'Weight' })}</th>
					<th>{$_('recipe.summary_table.qualifiers', { default: 'Qualifiers' })}</th>
				</tr>
			</thead>
			<tbody>
				{#if rows.length === 0}
					<tr>
						<td colspan="3" class="text-base-content/50">
							{$_('recipe.summary_table.no_ingredients', { default: 'No ingredients yet' })}
						</td>
					</tr>
				{:else}
					{#each rows as ingredient (ingredient.id)}
						<tr>
							<td>{ingredient.name}</td>
							<td class="whitespace-nowrap">{formatWeight(ingredient)}</td>
							<td>
								{#if hasQualifiers(ingredient)}
									<span class="flex flex-wrap items-center gap-x-2 gap-y-1">
										{#if ingredient.origin}
											<span
												>{$_('recipe.origin', { default: 'Origin' })}:
												{ingredient.origin.label}</span
											>
										{/if}
										{#each ingredient.labels as label (label.id ?? label.label)}
											<span>{label.label}</span>
										{/each}
										{#if ingredient.isFreshPlant}
											<span class="inline-flex items-center gap-1">
												{#if ingredient.isInSeason}
													<IconMaterialSymbolsSunnyOutline class="h-4 w-4" aria-hidden="true" />
													{$_('recipe.in_season', { default: 'In season' })}
												{:else}
													<IconMaterialSymbolsCloudOutline class="h-4 w-4" aria-hidden="true" />
													{$_('recipe.off_season', { default: 'Off season' })}
												{/if}
											</span>
										{/if}
									</span>
								{:else}
									<span class="text-base-content/50">
										{$_('recipe.summary_table.none', { default: '—' })}
									</span>
								{/if}
							</td>
						</tr>
					{/each}
				{/if}
			</tbody>
		</table>
	</div>
</div>
