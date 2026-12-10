<!--
  IngredientNavArrows.svelte

  Floating previous / next navigation between ingredient rows, mobile only.

  The ingredient rows are tall stacked forms on mobile, so moving from one
  ingredient to another requires a lot of scrolling. While an ingredient is
  focused, this widget shows two floating arrows (bottom right) that jump to the
  previous / next ingredient. The parent (`RecipeRowEditor`) owns the focus
  tracking and the actual jump action; this component is purely presentational.

  Props:
  - onPrevious: Called when the up arrow is activated.
  - onNext: Called when the down arrow is activated.
  - canGoPrevious: Whether a previous ingredient exists (disables the up arrow).
  - canGoNext: Whether a next ingredient exists (disables the down arrow).
  - onFocusOut: Forwarded `focusout` handler on the root, so the parent can clear
    the active ingredient when focus leaves the arrows.
  - element: Bindable root element, so the parent can keep the arrows visible
    while it has focus (see `RecipeRowEditor`'s `focusout` handling).
-->
<script lang="ts">
	import { _ } from '$lib/i18n';
	import IconMdiChevronUp from '@iconify-svelte/mdi/chevron-up';
	import IconMdiChevronDown from '@iconify-svelte/mdi/chevron-down';

	type Props = {
		onPrevious: () => void;
		onNext: () => void;
		canGoPrevious: boolean;
		canGoNext: boolean;
		onFocusOut?: (event: FocusEvent) => void;
		element?: HTMLElement | null;
	};

	let {
		onPrevious,
		onNext,
		canGoPrevious,
		canGoNext,
		onFocusOut,
		element = $bindable(null)
	}: Props = $props();

	/**
	 * Keep focus on the ingredient field when an arrow is pressed.
	 *
	 * Tapping a button would otherwise blur the input first; the parent reacts to
	 * `focusout` by hiding the arrows, unmounting them before `click` fires. Keeping
	 * focus on the field avoids that race and also stops the page from re-scrolling.
	 */
	function preventFocusSteal(event: MouseEvent) {
		event.preventDefault();
	}
</script>

<!-- `fixed` so it floats above the rows while scrolling, kept clear of the bottom
     edge and the iOS home indicator. `z-30` sits above the rows but below tag
     dropdowns (`z-100`), tooltips and toasts (`z-50`). -->
<div
	bind:this={element}
	class="fixed right-3 bottom-20 z-30 pb-[env(safe-area-inset-bottom)] lg:hidden"
	data-ingredient-nav
	onfocusout={onFocusOut}
>
	<div class="join join-vertical shadow-lg">
		<button
			type="button"
			class="btn btn-circle btn-sm join-item"
			disabled={!canGoPrevious}
			aria-label={$_('recipe.previous_ingredient', { default: 'Previous ingredient' })}
			onmousedown={preventFocusSteal}
			onclick={onPrevious}
		>
			<IconMdiChevronUp class="h-5 w-5" aria-hidden="true" />
		</button>
		<button
			type="button"
			class="btn btn-circle btn-sm join-item"
			disabled={!canGoNext}
			aria-label={$_('recipe.next_ingredient', { default: 'Next ingredient' })}
			onmousedown={preventFocusSteal}
			onclick={onNext}
		>
			<IconMdiChevronDown class="h-5 w-5" aria-hidden="true" />
		</button>
	</div>
</div>
