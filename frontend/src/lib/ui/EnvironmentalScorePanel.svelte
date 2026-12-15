<!--
  EnvironmentalScorePanel.svelte

  Displays the environmental cost score of a recipe: the static Open Food Facts
  logo built from the ECS values, plus a caption with the numbers.

  This is a pure presentational component: it does not know about loading or
  error states beyond the props it receives — the parent page (`score/+page`)
  owns the fetch and lifecycle logic. The panel is only rendered for France,
  so the page decides when to mount it.

  Props:
  - score: The environmental impact response from the backend, or null.
  - isLoading: Whether the score is currently being computed.
  - isPending: Whether the displayed score no longer matches the current recipe
    (or has not been computed yet). The stale logo is hidden while pending.
  - error: The i18n key of a friendly error message, if the computation failed.
-->
<script lang="ts">
	import { _ } from '$lib/i18n';
	import { buildEnvironmentalCostLogoUrl } from '$lib/api/environmentalCost';
	import type { EnvironmentalScoreResponse } from '$lib/api/recipe';

	type Props = {
		score?: EnvironmentalScoreResponse | null;
		isLoading?: boolean;
		isPending?: boolean;
		error?: string | null;
	};

	let { score = null, isLoading = false, isPending = false, error = null }: Props = $props();

	/** The rounded ECS values, reused for both the logo URL and the caption. */
	let productPoints = $derived(score ? Math.round(score.ecsPerProduct) : null);
	let per100Points = $derived(score ? Math.round(score.ecsPer100gOr100ml) : null);

	/** The per-100 basis ("100g" or "100ml"), falling back to "100g" when empty. */
	let basis = $derived(score?.ecsPer?.trim() || '100g');

	/** Logo URL for the current score, null until a score is available. */
	let logoUrl = $derived(
		score
			? buildEnvironmentalCostLogoUrl(score.ecsPerProduct, score.ecsPer100gOr100ml, score.ecsPer)
			: null
	);
</script>

<div id="environmental-score-panel" class="bg-base-200 rounded-lg p-4">
	<div class="indicator mt-2 flex">
		<h2 class="text-lg font-semibold">
			{$_('recipe.environmental_score', { default: 'Environmental Score' })}
			<span class="badge badge-warning">beta</span>
		</h2>
	</div>
	{#if isLoading}
		<div class="flex items-center gap-3 py-4">
			<span class="loading loading-spinner loading-lg"></span>
			<span>
				{$_('recipe.environmental_score_computing', {
					default: 'Computing environmental score…'
				})}
			</span>
		</div>
	{:else if error}
		<!-- Not a hard error: a neutral warning icon + message, no red alert. -->
		<div class="text-base-content/70 mt-2 flex items-center gap-2 text-sm" role="status">
			<svg
				xmlns="http://www.w3.org/2000/svg"
				class="h-5 w-5 shrink-0"
				fill="none"
				viewBox="0 0 24 24"
				stroke="currentColor"
				stroke-width="2"
				aria-hidden="true"
			>
				<path
					stroke-linecap="round"
					stroke-linejoin="round"
					d="M12 9v4m0 4h.01M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0Z"
				/>
			</svg>
			<span>{$_(error, { default: 'Environmental score unavailable.' })}</span>
		</div>
	{:else if isPending}
		<!-- The recipe changed (or the score has not been computed yet): hide the
		     stale logo so it is never shown next to a recipe it doesn't match. -->
		<p class="text-base-content/70 mt-2 text-sm" aria-live="polite">
			{$_('recipe.environmental_score_pending', {
				default: 'Environmental score will update soon…'
			})}
		</p>
	{:else if score?.ecsPerProduct != null && logoUrl}
		<div class="mt-2 flex flex-col items-center gap-2">
			<img
				src={logoUrl}
				alt={$_('recipe.environmental_score_alt', { default: 'Environmental score' })}
				id="environmental-score-logo"
				class="h-32"
			/>
			<span class="text-base-content/70 text-sm">
				{$_('recipe.environmental_cost_caption', {
					default:
						'Environmental cost: {product} points for the recipe, {per100} points per {basis}',
					values: { product: productPoints, per100: per100Points, basis }
				})}
			</span>
		</div>
	{:else}
		<p class="text-base-content/70 mt-2 text-sm">
			{$_('recipe.environmental_cost_unavailable', {
				default: 'Environmental score unavailable.'
			})}
		</p>
	{/if}
</div>
