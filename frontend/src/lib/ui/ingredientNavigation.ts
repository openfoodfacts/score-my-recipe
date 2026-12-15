/**
 * ingredientNavigation.ts
 *
 * DOM helpers backing the mobile previous/next ingredient navigation
 * (see `IngredientNavArrows.svelte` and `RecipeRowEditor.svelte`).
 *
 * `IngredientLine` rows are `display: contents`, so a row has no box of its own:
 * scroll-margin tricks on the row are ignored and `scrollIntoView` cannot honour
 * a variable offset. These helpers therefore work on the row's first rendered
 * element and subtract the sticky navbar height explicitly.
 */

/** Read the measured sticky navbar height, published as a CSS variable by the layout. */
function readNavbarHeight(): number {
	const value = getComputedStyle(document.documentElement).getPropertyValue('--app-navbar-height');
	return parseFloat(value) || 0;
}

/**
 * Scroll an element to the top of the viewport, just below the sticky navbar.
 *
 * Uses `window.scrollTo` rather than `scrollIntoView` because the latter cannot
 * subtract a dynamic offset and would tuck the element under the fixed navbar.
 */
export function scrollBelowNavbar(element: Element, behavior: ScrollBehavior = 'smooth') {
	const top = element.getBoundingClientRect().top + window.scrollY - readNavbarHeight();
	window.scrollTo({ top, behavior });
}

/**
 * Focus an element without letting the browser re-scroll to it.
 *
 * Used after a manual scroll so the scroll target (the form top) stays in view
 * instead of being replaced by a focus-induced scroll to the field itself.
 */
export function focusWithoutScroll(element: HTMLElement | null) {
	element?.focus({ preventScroll: true });
}
