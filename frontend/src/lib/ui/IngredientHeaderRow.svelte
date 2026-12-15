<!--
  IngredientHeaderRow.svelte

  The column header of the ingredient editor, shown once above all rows on `lg`
  and up. It shares `INGREDIENT_GRID_CLASSES` with `IngredientLine` so its cells
  sit in the same grid tracks as the fields below.

  The column captions live here (and in the mobile captions of `IngredientLine`)
  as the single source of truth for their text and helper tooltips, so the two
  places cannot drift apart.

  On mobile the header is hidden via `display: none` (`hidden lg:grid`), so its
  `FieldLabel` helper-tooltip buttons stay out of the tab order there without
  `aria-hidden` hiding the interactive controls from assistive technology.

  Props:
  - actionLabel: Caption for the trailing action column.
-->
<script lang="ts">
	import { _ } from '$lib/i18n';
	import FieldLabel from './FieldLabel.svelte';
	import { INGREDIENT_GRID_CLASSES } from './ingredientGrid';

	type Props = {
		actionLabel: string;
	};

	let { actionLabel }: Props = $props();
</script>

<!-- The bottom border separates the header from the first row (rows themselves
     only draw a top border from the second one on, so nothing is doubled).
     Sticky below the app navbar (`--app-navbar-height`, measured by the layout)
     so the column captions stay visible while scrolling. The opaque `bg-base-100`
     hides the rows sliding underneath; `z-10` keeps it under the navbar (`z-50`)
     and the tag/tooltip popups (`z-50`/`z-100`). -->
<div
	class="{INGREDIENT_GRID_CLASSES} border-base-400 bg-base-100 sticky top-(--app-navbar-height) z-10 hidden lg:grid lg:items-end lg:border-b lg:border-dashed"
>
	<FieldLabel
		text={$_('recipe.ingredient_name', { default: 'Ingredient name' })}
		help={$_('helpers.ingredient_name', {
			default:
				'The name as written in the recipe. It is never changed when you match the ingredient.'
		})}
		helpLabel={$_('helpers.more_info', { default: 'More information' })}
	/>
	<FieldLabel
		text={$_('recipe.codified_ingredient', { default: 'Environment match' })}
		help={$_('helpers.codified_ingredient', {
			default:
				'The Open Food Facts / Agribalyse ingredient your recipe is matched against to compute the ' +
				'impact. Matching changes this field only: your ingredient name stays as you wrote it.'
		})}
		helpLabel={$_('helpers.more_info', { default: 'More information' })}
	/>
	<FieldLabel text={$_('recipe.quantity', { default: 'Quantity' })} />
	<FieldLabel text={$_('recipe.unit', { default: 'Unit' })} />
	<FieldLabel
		text={$_('recipe.grams', { default: 'Grams' })}
		help={$_('helpers.grams', {
			default:
				'Quantity in grams, used for the green-score computation. ' +
				'Converted from the quantity and unit via the API for non-gram units.'
		})}
		helpLabel={$_('helpers.more_info', { default: 'More information' })}
	/>
	<FieldLabel
		text={$_('recipe.labels', { default: 'Labels' })}
		help={$_('helpers.labels', {
			default:
				'Official certifications (e.g. Organic, Label Rouge, Fair Trade) that grant Green-Score bonuses.'
		})}
		helpLabel={$_('helpers.more_info', { default: 'More information' })}
	/>
	<FieldLabel
		text={$_('recipe.fresh_plant', { default: 'Fresh fruit/veg' })}
		help={$_('helpers.seasonality', {
			default: 'Check if seasonal fruits and vegetables are produced in season for a score bonus.'
		})}
		helpLabel={$_('helpers.more_info', { default: 'More information' })}
	/>
	<FieldLabel
		text={$_('recipe.origin', { default: 'Origin' })}
		help={$_('helpers.origin', {
			default: 'Geographical origin of the ingredient, used to evaluate transportation impact.'
		})}
		helpLabel={$_('helpers.more_info', { default: 'More information' })}
	/>
	<span class="label py-1">
		<span class="label-text text-xs">{actionLabel}</span>
	</span>
</div>
