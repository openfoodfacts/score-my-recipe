<!--
  GreenScore.svelte

  Displays only the green-score logo (the SVG matching the letter grade returned
  by the backend) together with the numeric score.

  This is a pure presentational component: it does not know about loading or
  error states — those are handled by the parent `ScoreDisplay` component.

  Props:
  - letterGrade: The letter grade ("A+", "A", ... "F"), or null if unavailable.
  - numericScore: The numeric score (0-100), or null.
  - size: Logo size, used to render a compact badge in lists.
  - showNumeric: Whether to render the numeric score below the logo.
-->
<script lang="ts">
	import { _ } from '$lib/i18n';

	type Props = {
		letterGrade?: string | null;
		numericScore?: number | null;
		size?: 'sm' | 'md' | 'lg';
		showNumeric?: boolean;
	};

	let {
		letterGrade = null,
		numericScore = null,
		size = 'lg',
		showNumeric = true
	}: Props = $props();

	/** Logo height for each supported size. */
	const sizeClasses = {
		sm: 'h-10',
		md: 'h-20',
		lg: 'h-32'
	};

	// Map each green-score SVG asset to its letter grade key.
	// Keys use a lowercase, hyphenated form of the grade (e.g. "A+" -> "a-plus").
	const scoreLogos = import.meta.glob<string>('$lib/assets/green-score/green-score-*.svg', {
		eager: true,
		query: '?url',
		import: 'default'
	});

	/**
	 * Convert a letter grade to the asset key used in the file names.
	 * @param grade - The letter grade (e.g. "A+", "B").
	 * @returns The asset key (e.g. "a-plus", "b").
	 */
	function gradeToAssetKey(grade: string): string {
		return grade.toLowerCase().replace('+', '-plus');
	}

	/** Resolve the SVG URL for the current letter grade, falling back to "unknown". */
	let scoreLogoUrl = $derived.by(() => {
		const key = letterGrade ? gradeToAssetKey(letterGrade) : 'unknown';
		const matching = Object.entries(scoreLogos).find(([path]) =>
			path.endsWith(`green-score-${key}.svg`)
		);
		const unknown = Object.entries(scoreLogos).find(([path]) =>
			path.endsWith('green-score-unknown.svg')
		)?.[1];
		return matching?.[1] ?? unknown ?? '';
	});
</script>

<div class="flex flex-col items-center gap-2">
	<img
		src={scoreLogoUrl}
		alt={letterGrade ?? 'unknown'}
		id="green-score-logo"
		class={sizeClasses[size]}
	/>
	{#if showNumeric && numericScore !== null}
		<span class="text-base-content/70 text-sm">
			{$_('recipe.numeric_score', { default: 'Score' })}: {numericScore.toFixed(1)}/100
		</span>
	{/if}
</div>
