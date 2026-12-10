<!--
  FieldLabel.svelte

  The small caption shown above a form field inside an ingredient row.

  It is used both as the desktop column header (rendered once, in the header row
  of `RecipeRowEditor`) and as the per-field caption on mobile (rendered inside
  each `IngredientLine` cell, hidden from `lg` up where the shared header takes
  over). It centralises the caption + helper-tooltip + status-icon markup that
  used to be repeated for every column of every row.

  Props:
  - text: The caption text.
  - for: Optional id of the field the caption describes (native `<label for>`).
  - help: Optional tooltip text; renders a helper tooltip when provided.
  - helpLabel: Accessible label for the helper tooltip trigger.
  - error: When true, the caption is coloured with the error token.
  - class: Extra classes forwarded to the `<label>` (e.g. responsive hiding).
  - icon: Optional snippet rendered after the tooltip (status/warning icons).
-->
<script lang="ts">
	import type { Snippet } from 'svelte';
	import HelperTooltip from './HelperTooltip.svelte';

	type Props = {
		text: string;
		for?: string;
		help?: string;
		helpLabel?: string;
		error?: boolean;
		class?: string;
		icon?: Snippet;
	};

	let {
		text,
		for: forId,
		help,
		helpLabel = 'More information',
		error = false,
		class: extraClass = '',
		icon
	}: Props = $props();
</script>

<!-- `whitespace-normal` overrides DaisyUI's `label-text` nowrap so captions
     wrap instead of overflowing narrow grid cells (e.g. the French
     "Correspondance environnementale"). Header cells align their captions via
     `lg:items-end`, so multi-line headers keep the labels on the field line. -->
<label class="label h-auto py-1 {extraClass}" for={forId}>
	<span class="flex min-w-0 items-start gap-1.5 lg:items-center">
		<span class="label-text min-w-0 text-xs break-words whitespace-normal" class:text-error={error}
			>{text}</span
		>
		{#if help}
			<HelperTooltip tip={help} ariaLabel={helpLabel} />
		{/if}
		{#if icon}
			{@render icon()}
		{/if}
	</span>
</label>
