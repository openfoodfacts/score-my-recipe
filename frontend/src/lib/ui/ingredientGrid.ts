/**
 * ingredientGrid.ts
 *
 * Single source of truth for the ingredient editor layout.
 *
 * The header row (in `RecipeRowEditor`) and every `IngredientLine` share the
 * exact same grid tracks, so columns line up across all rows.
 *
 * The grid is applied to the *container* rather than to each row: a per-row
 * grid would give every row its own independent track sizing, which is exactly
 * the misalignment the table-like layout is meant to remove.
 *
 * Two layouts, driven by CSS only (no JS):
 * - mobile (default): a 2-column grid where each field is a full-width
 *   label + value stack; long fields span both columns.
 * - `lg` and up: one flat table row, with fixed widths for the narrow numeric
 *   and action columns and `fr` weights for the flexible text columns.
 *
 * Keep the number and order of the `lg:grid-cols-[...]` tracks in sync with
 * the cells emitted by `IngredientLine`:
 * name | match | quantity | unit | grams | labels | fresh | origin | delete.
 */
export const INGREDIENT_GRID_CLASSES =
	'grid grid-cols-2 gap-x-3 gap-y-2 items-start ' +
	'lg:grid-cols-[minmax(0,2fr)_minmax(0,2fr)_5.5rem_8rem_5rem_minmax(0,2fr)_12rem_minmax(0,2fr)_2.5rem] lg:gap-y-0';
