<!--
  IngredientLine.svelte
  
  A single row component representing one ingredient in the recipe editor.
  Contains fields for: name, weight, codified ingredient, labels, fresh plant + seasonality, origin, and delete action.
  
  Props:
  - ingredient: The ingredient data object (bindable - changes propagate to parent)
  - ingredientsTaxonomy: List of codified ingredient options
  - labelsTaxonomy: List of available labels for autocomplete
  - countriesTaxonomy: List of countries for origin autocomplete
  - isLastItem: Whether this is the last item in the list (controls new line creation)
  - onDelete: Callback when delete button is clicked
-->
<script lang="ts">
	import type { components } from '../../api-schema';
	import { _ } from '$lib/i18n';
	import Tags from './Tags.svelte';
	import HelperTooltip from './HelperTooltip.svelte';
	import IconMdiDelete from '@iconify-svelte/mdi/delete';
	import IconMdiAlertOutline from '@iconify-svelte/mdi/alert-outline';
	import IconMdiLeaf from '@iconify-svelte/mdi/leaf';
	import IconMaterialSymbolsSunnyOutline from '@iconify-svelte/material-symbols/sunny-outline';
	import IconMaterialSymbolsCloudOutline from '@iconify-svelte/material-symbols/cloud-outline';
	import type {
		CodifiedIngredient,
		Ingredient,
		IngredientSuggestion,
		TaxonomyItem
	} from '$lib/types/ingredient';
	import { isIngredientEmpty, isIngredientNotEmpty } from '$lib/types/ingredient';
	import { createQuantityConvert, createCompatibleUnits } from './quantityConvert.svelte';

	type Props = {
		// The ingredient data object (bindable): name, weight, etc.
		ingredient: Ingredient;
		isFirstItem?: boolean;
		isLastItem?: boolean;
		// Ingredient ids flagged as missing in the last computed green-score.
		missingIngredientIds?: string[];
		scoreNotes?: components['schemas']['Note'][];
		onDelete?: (id: string) => void;
		onNotEmpty?: () => void; // Optional callback for when line becomes non-empty
	};

	let {
		ingredient = $bindable(),
		isFirstItem = false, // eslint-disable-line @typescript-eslint/no-unused-vars
		isLastItem = false,
		missingIngredientIds = [],
		scoreNotes = [],
		onDelete,
		onNotEmpty
	}: Props = $props();

	/** Whether this ingredient was not accounted for in the last green-score. */
	let isMissing = $derived(missingIngredientIds.includes(ingredient.id));
	/** Notes explaining why some labels were not used in the last green-score. */
	let labelNotes = $derived(
		scoreNotes.filter((note) =>
			['notes.label_not_scored', 'notes.label_restricted'].includes(note.id)
		)
	);

	/** Distinct messages of ``labelNotes``, shown together in the label warning tooltip. */
	let labelNotesTip = $derived([
		...new Set(labelNotes.map((note) => note.message).filter(Boolean))
	] as string[]);

	// Track if this ingredient was empty when the component was created
	// This is used to detect when user starts typing in an empty last line
	let wasEmptyOnMount = $state(ingredient.name === '');
	let isNotEmpty = $derived(wasEmptyOnMount && isIngredientNotEmpty(ingredient));

	/** Whether a non-empty ingredient has a zero or missing quantity, which excludes
	 * it from score computation. The always-present empty line remains unflagged. */
	let isZeroWeight = $derived(
		isIngredientNotEmpty(ingredient) && (ingredient.weight === 0 || ingredient.weight == null)
	);

	// --- Quantity convert + compatible units (extracted) --------------------
	// The convert lifecycle (debounce, abort, last-converted guard) and the
	// compatible-units fetching live in a dedicated runes module so this
	// component stays focused on layout and presentation.
	const quantityState = createQuantityConvert(ingredient);
	const unitsState = createCompatibleUnits(ingredient);

	// trigger onNotEmpty when isNoteEmpty becomes true
	$effect(() => {
		if (isNotEmpty && onNotEmpty) {
			onNotEmpty();
		}
	});

	/**
	 * Handle delete button click
	 */
	function handleDelete() {
		onDelete?.(ingredient.id);
	}

	/**
	 * Toggle the "fresh fruit or vegetable" flag.
	 *
	 * When the ingredient is no longer a fresh plant, seasonality is reset to
	 * off-season (`false`): the seasonal state is meaningless without it.
	 */
	function toggleFreshPlant() {
		ingredient.isFreshPlant = !ingredient.isFreshPlant;
		if (!ingredient.isFreshPlant) {
			ingredient.isInSeason = false;
		}
	}

	/**
	 * Apply the "environment match" selected by the user.
	 *
	 * The field is suggestion-only (see `restrictToSuggestions` on the Tags
	 * input), and clearing it yields `null`: a match is always a real taxonomy
	 * node, "not matched" is never encoded as free text.
	 *
	 * The ingredient's own name is deliberately left untouched: editing the
	 * match never rewrites what the recipe says.
	 */
	function handleCodifiedIngredientChange(newTags: TaxonomyItem[]) {
		const selected = newTags[0] ?? null;
		const tag: CodifiedIngredient | null =
			selected && selected.id !== null ? { ...selected, id: selected.id } : null;
		ingredient.codifiedIngredient = tag;

		// Reset or Prefill seasonality from the suggestion metadata
		if (tag) {
			const suggestion = tag as IngredientSuggestion;
			ingredient.isFreshPlant = suggestion.is_fresh_plant ?? false;
			ingredient.isInSeason = suggestion.is_in_season ?? false;
		} else {
			ingredient.isFreshPlant = false;
			ingredient.isInSeason = false;
		}
	}
</script>

<div class="flex flex-col gap-2 rounded-lg p-3 sm:flex-row sm:items-start">
	<!-- Ingredient name: the recipe's own wording, free text -->
	<div class="flex grow-3 flex-col">
		<label class="label py-1" for="ingredient-name-{ingredient.id}">
			<span class="flex items-center gap-1.5">
				<span class="label-text text-xs">
					{$_('recipe.ingredient_name', { default: 'Ingredient name' })}
				</span>
				<HelperTooltip
					tip={$_('helpers.ingredient_name', {
						default:
							'The name as written in the recipe. It is never changed when you match the ingredient.'
					})}
					ariaLabel={$_('helpers.more_info', { default: 'More information' })}
				/>
			</span>
		</label>
		<input
			id="ingredient-name-{ingredient.id}"
			type="text"
			class="input input-bordered w-full"
			placeholder={$_('recipe.ingredient_name_placeholder', { default: 'e.g. Tomato' })}
			bind:value={ingredient.name}
		/>
	</div>

	<!-- Match: the taxonomy ingredient used for the score ("environment match") -->
	<div class="flex grow-3 flex-col">
		<label class="label py-1" for="ingredient-codified-{ingredient.id}">
			<span class="flex items-center gap-1.5">
				<span class="label-text text-xs" class:text-error={isMissing}
					>{$_('recipe.codified_ingredient', { default: 'Environment match' })}</span
				>
				{#if isMissing}
					<!-- Screen-reader status: the missing state is otherwise conveyed
					     only by colour + icon, so expose it as text here. -->
					<span class="sr-only">
						{$_('recipe.ingredient_not_accounted', { default: 'Not accounted' })}
					</span>
				{/if}
				<HelperTooltip
					tip={$_('helpers.codified_ingredient', {
						default:
							'The Open Food Facts / Agribalyse ingredient your recipe is matched against to compute the ' +
							'impact. Matching changes this field only: your ingredient name stays as you wrote it.'
					})}
					ariaLabel={$_('helpers.more_info', { default: 'More information' })}
				/>
				{#if isMissing}
					<!-- Stop icon is itself the tooltip trigger (via HelperTooltip's
					     custom icon snippet) explaining why the ingredient is not
					     accounted for in the green-score. -->
					<HelperTooltip
						tip={$_('recipe.ingredient_not_accounted_tooltip', {
							default:
								'We could not find a correspondence in our impact database for this ingredient'
						})}
						ariaLabel={$_('helpers.more_info', { default: 'More information' })}
					>
						{#snippet icon()}
							<IconMdiAlertOutline
								class="text-error h-4 w-4 shrink-0 transition-colors duration-200"
								aria-hidden="true"
							/>
						{/snippet}
					</HelperTooltip>
				{/if}
			</span>
		</label>
		<Tags
			tagtype="ingredients"
			id="ingredient-codified-{ingredient.id}"
			tags={ingredient.codifiedIngredient ? [ingredient.codifiedIngredient] : []}
			onChange={handleCodifiedIngredientChange}
			single={true}
			invalid={isMissing}
			restrictToSuggestions={true}
		>
			{#snippet suggestionIcon(item)}
				<!-- Show a leaf icon for ingredients that have an EF score (are scorable
				     in the green-score). The snippet receives a TaxonomyItem from Tags;
				     for ingredients it is an IngredientSuggestion carrying hasEfScore. -->
				{@const suggestion = item as IngredientSuggestion}
				{#if suggestion.hasEfScore}
					<span
						title={$_('recipe.ingredient_scorable', {
							default: 'This ingredient can be counted in the green score'
						})}
					>
						<IconMdiLeaf class="h-4 w-4 shrink-0" aria-hidden="true" />
						<span class="sr-only">
							{$_('recipe.ingredient_scorable', {
								default: 'This ingredient can be counted in the green score'
							})}
						</span>
					</span>
				{/if}
			{/snippet}
		</Tags>
	</div>

	<!-- Quantity -->
	<div class="flex w-20 flex-col">
		<label class="label py-1" for="ingredient-quantity-{ingredient.id}">
			<span class="label-text text-xs">
				{$_('recipe.quantity', { default: 'Quantity' })}
			</span>
		</label>
		<input
			id="ingredient-quantity-{ingredient.id}"
			type="number"
			class="input input-bordered w-full"
			placeholder="0"
			bind:value={ingredient.quantityValue}
			min="0"
		/>
	</div>

	<!-- Unit -->
	<div class="flex w-32 flex-col">
		<label class="label py-1" for="ingredient-unit-{ingredient.id}">
			<span class="label-text text-xs">
				{$_('recipe.unit', { default: 'Unit' })}
			</span>
		</label>
		<Tags
			tagtype="units"
			id="ingredient-unit-{ingredient.id}"
			tags={ingredient.quantityUnit ? [ingredient.quantityUnit] : []}
			onChange={(newTags) => {
				ingredient.quantityUnit = newTags[0] ?? null;
			}}
			single={true}
			minChars={0}
			selectListClasses="min-w-48"
			allowedItems={unitsState.compatibleUnits}
			restrictToSuggestions={true}
		/>
	</div>

	<!-- Grams (non-editable display, converted via the API for non-gram units) -->
	<div class="flex w-20 flex-col">
		<label class="label py-1">
			<span class="flex items-center gap-1.5">
				<span
					class="label-text text-xs"
					class:text-error={quantityState.convertError ||
						(!quantityState.isConverting && isZeroWeight)}
					>{$_('recipe.grams', { default: 'Grams' })}</span
				>
				{#if quantityState.convertError}
					<!-- Screen-reader status: the conversion error is otherwise conveyed
					     only by colour + icon, so expose it as text here. -->
					<span class="sr-only">
						{$_('recipe.ingredient_conversion_error', { default: 'Conversion error' })}
					</span>
				{:else if !quantityState.isConverting && isZeroWeight}
					<!-- Screen-reader status: the zero-quantity state is otherwise
					     conveyed only by colour + icon, so expose it as text here. -->
					<span class="sr-only">
						{$_('recipe.ingredient_zero_quantity', { default: 'Zero quantity' })}
					</span>
				{/if}
				<HelperTooltip
					tip={$_('helpers.grams', {
						default:
							'Quantity in grams, used for the green-score computation. ' +
							'Converted from the quantity and unit via the API for non-gram units.'
					})}
					ariaLabel={$_('helpers.more_info', { default: 'More information' })}
				/>
				{#if quantityState.convertError}
					<HelperTooltip
						tip={$_('recipe.ingredient_conversion_error_tooltip', {
							default:
								'The quantity could not be converted to grams for this unit. ' +
								'Try a different unit or quantity.'
						})}
						ariaLabel={$_('helpers.more_info', { default: 'More information' })}
					>
						{#snippet icon()}
							<IconMdiAlertOutline
								class="text-error h-4 w-4 shrink-0 transition-colors duration-200"
								aria-hidden="true"
							/>
						{/snippet}
					</HelperTooltip>
				{:else if !quantityState.isConverting && isZeroWeight}
					<HelperTooltip
						tip={$_('recipe.ingredient_zero_quantity_tooltip', {
							default:
								"This ingredient's quantity is 0g, so it cannot be taken into account in the calculation."
						})}
						ariaLabel={$_('helpers.more_info', { default: 'More information' })}
					>
						{#snippet icon()}
							<IconMdiAlertOutline
								class="text-error h-4 w-4 shrink-0 transition-colors duration-200"
								aria-hidden="true"
							/>
						{/snippet}
					</HelperTooltip>
				{/if}
			</span>
		</label>
		<div
			id="ingredient-grams-{ingredient.id}"
			class="flex h-10 w-full items-center text-sm {quantityState.convertError
				? 'text-error'
				: !quantityState.isConverting && isZeroWeight
					? 'text-error'
					: 'text-base-content/70'}"
		>
			{#if quantityState.isConverting}
				<span class="loading loading-spinner loading-sm"></span>
			{:else}
				{ingredient.weight ?? 0}
			{/if}
		</div>
	</div>

	<!-- Labels -->
	<div class="flex grow-3 flex-col">
		<label class="label py-1" for="ingredient-labels-{ingredient.id}">
			<span class="flex items-center gap-1.5">
				<span class="label-text text-xs" id="ingredient-labels-label-{ingredient.id}"
					>{$_('recipe.labels', { default: 'Labels' })}</span
				>
				<HelperTooltip
					tip={$_('helpers.labels', {
						default:
							'Official certifications (e.g. Organic, Label Rouge, Fair Trade) that grant Green-Score bonuses.'
					})}
					ariaLabel={$_('helpers.more_info', { default: 'More information' })}
				/>
				{#if labelNotesTip.length}
					<!-- Stop icon is itself the tooltip trigger (via HelperTooltip's
					     custom icon snippet) listing why some labels are not scored,
					     mirroring the zero-quantity / not-accounted warnings. -->
					<HelperTooltip
						tip={labelNotesTip.join('\n')}
						ariaLabel={$_('recipe.ingredient_labels_not_scored', {
							default: 'Some labels are not included in the Green-Score'
						})}
					>
						{#snippet icon()}
							<IconMdiAlertOutline
								class="text-warning h-4 w-4 shrink-0 transition-colors duration-200"
								aria-hidden="true"
							/>
						{/snippet}
					</HelperTooltip>
				{/if}
			</span>
		</label>
		<Tags tagtype="labels" bind:tags={ingredient.labels} />
	</div>

	<!-- Fresh fruit/vegetable + seasonality -->
	<div class="flex w-48 flex-col">
		<label class="label py-1" for="ingredient-fresh-{ingredient.id}">
			<span class="flex items-center gap-1.5">
				<span class="label-text text-xs" id="ingredient-fresh-label-{ingredient.id}"
					>{$_('recipe.fresh_plant', { default: 'Fresh fruit/veg' })}</span
				>
				<HelperTooltip
					tip={$_('helpers.seasonality', {
						default:
							'Check if seasonal fruits and vegetables are produced in season for a score bonus.'
					})}
					ariaLabel={$_('helpers.more_info', { default: 'More information' })}
				/>
			</span>
		</label>
		<div class="flex min-h-10 items-center gap-2">
			<input
				id="ingredient-fresh-{ingredient.id}"
				type="checkbox"
				class="checkbox checkbox-primary"
				checked={ingredient.isFreshPlant}
				onchange={toggleFreshPlant}
				aria-labelledby="ingredient-fresh-label-{ingredient.id}"
			/>
			{#if ingredient.isFreshPlant}
				<!-- Vertical selector: off-season (default, top) / in-season (bottom) -->
				<div
					class="join join-vertical"
					role="group"
					aria-label={$_('recipe.seasonality', { default: 'Seasonality' })}
				>
					<button
						type="button"
						class="btn btn-xs join-item"
						class:btn-active={!ingredient.isInSeason}
						aria-pressed={!ingredient.isInSeason}
						onclick={() => (ingredient.isInSeason = false)}
					>
						<IconMaterialSymbolsCloudOutline class="h-4 w-4" aria-hidden="true" />
						{$_('recipe.off_season', { default: 'Off season' })}
					</button>
					<button
						type="button"
						class="btn btn-xs join-item"
						class:btn-active={ingredient.isInSeason}
						aria-pressed={ingredient.isInSeason}
						onclick={() => (ingredient.isInSeason = true)}
					>
						<IconMaterialSymbolsSunnyOutline class="h-4 w-4" aria-hidden="true" />
						{$_('recipe.in_season', { default: 'In season' })}
					</button>
				</div>
			{/if}
		</div>
	</div>

	<!-- Origin -->
	<div class="flex grow-3 flex-col">
		<label class="label py-1" for="ingredient-origin-{ingredient.id}">
			<span class="flex items-center gap-1.5">
				<span class="label-text text-xs" id="ingredient-origin-label-{ingredient.id}"
					>{$_('recipe.origin', { default: 'Origin' })}</span
				>
				<HelperTooltip
					tip={$_('helpers.origin', {
						default:
							'Geographical origin of the ingredient, used to evaluate transportation impact.'
					})}
					ariaLabel={$_('helpers.more_info', { default: 'More information' })}
				/>
			</span>
		</label>
		<Tags
			tagtype="countries"
			tags={ingredient.origin ? [ingredient.origin] : []}
			onChange={(newTags) => {
				ingredient.origin = newTags[0] ?? null;
			}}
			single={true}
		/>
	</div>

	<!-- Delete Button -->
	<div class="flex w-12 flex-col items-end justify-center pb-1">
		{#if !(isLastItem && isIngredientEmpty(ingredient))}
			<button
				class="btn btn-circle btn-ghost btn-sm text-error mt-2"
				onclick={handleDelete}
				aria-label={$_('recipe.delete_ingredient', { default: 'Delete ingredient' })}
			>
				<IconMdiDelete class="h-5 w-5" />
			</button>
		{/if}
	</div>
</div>
