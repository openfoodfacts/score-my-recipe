<script lang="ts">
	import { resolve } from '$app/paths';
	import { _ } from '$lib/i18n';
	import ingredientAnalysisImg from '$lib/assets/illustrations/ingredient-quantity-analysis.svg';

	const parseSnippet = `curl -X POST https://recipes-api.openfoodfacts.org/v1/parse_text \\
  -H "Content-Type: application/json" \\
  -d '{
    "text": "200g de lentilles bio origine France\\n400g de tomates\\n30g de beurre",
    "lang": "fr"
  }'`;

	const scoreSnippet = `curl -X POST https://recipes-api.openfoodfacts.org/v1/green-score \\
  -H "Content-Type: application/json" \\
  -d '{
    "ingredients": [
      {
        "id": "1",
        "name": "lentilles",
        "weight": 200,
        "codifiedIngredient": { "id": "en:lentil", "label": "lentil", "isInTaxonomy": true },
        "labels": [{ "id": "en:organic", "label": "organic", "isInTaxonomy": true }],
        "origin": { "id": "en:france", "label": "France", "isInTaxonomy": true },
        "isFreshPlant": false,
        "isInSeason": false
      }
    ],
    "country": "FR",
    "lang": "fr"
  }'`;

	let copiedTarget = $state<string | null>(null);

	async function copySnippet(id: string, text: string) {
		try {
			await navigator.clipboard.writeText(text);
			copiedTarget = id;
			setTimeout(() => {
				if (copiedTarget === id) copiedTarget = null;
			}, 2000);
		} catch {
			copiedTarget = null;
		}
	}
</script>

<svelte:head>
	<title>{$_('api_page.title')}</title>
</svelte:head>

<section class="relative overflow-hidden px-6 py-20 lg:py-28">
	<div
		class="bg-primary/10 absolute top-0 right-0 -mt-20 -mr-20 h-96 w-96 rounded-full opacity-60 blur-3xl"
		aria-hidden="true"
	></div>
	<div
		class="bg-secondary/20 absolute bottom-0 left-0 -mb-20 -ml-20 h-80 w-80 rounded-full opacity-50 blur-3xl"
		aria-hidden="true"
	></div>

	<div class="relative z-10 mx-auto max-w-4xl text-center">
		<div
			class="badge badge-outline badge-lg border-primary text-primary bg-base-100 mb-8 gap-2 px-4 py-4 text-sm font-bold shadow-sm"
		>
			{$_('api_page.badge')}
		</div>
		<h1 class="mb-8 text-4xl leading-[1.1] font-extrabold md:text-6xl">
			{$_('api_page.hero_title')} <br />
			<span class="text-primary">{$_('api_page.hero_highlight')}</span>
		</h1>
		<p
			class="text-base-content/75 mx-auto mb-12 max-w-2xl text-lg leading-relaxed font-medium md:text-xl"
		>
			{$_('api_page.hero_description')}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a
				href="https://github.com/openfoodfacts/score-my-recipe/blob/main/docs/tutorial-integrate-green-score.md"
				target="_blank"
				rel="noopener noreferrer"
				class="btn btn-primary btn-lg"
			>
				{$_('api_page.cta_tutorial')}
			</a>
			<a href={resolve('/add')} class="btn btn-outline btn-lg">
				{$_('api_page.cta_demo')}
			</a>
		</div>
		<div class="mx-auto mt-14 max-w-2xl">
			<img
				src={ingredientAnalysisImg}
				alt={$_('api_page.illustration_analysis_alt')}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<h2 class="mb-14 text-center text-3xl font-extrabold">{$_('api_page.who_title')}</h2>

		<div class="grid gap-8 md:grid-cols-3">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.who1_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.who1_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.who2_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.who2_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.who3_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.who3_desc')}</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-100 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<h2 class="mb-14 text-center text-3xl font-extrabold">{$_('api_page.features_title')}</h2>

		<div class="grid gap-8 md:grid-cols-2">
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.feature1_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.feature1_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.feature2_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.feature2_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.feature3_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.feature3_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('api_page.feature4_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('api_page.feature4_desc')}</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section id="quickstart" class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-5xl">
		<div class="mx-auto mb-12 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">{$_('api_page.quickstart_title')}</h2>
			<p class="text-base-content/70 text-lg font-medium">{$_('api_page.quickstart_subtitle')}</p>
		</div>

		<div class="space-y-8">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div class="mb-3 flex items-center justify-between gap-4">
						<h3 class="text-lg font-bold">{$_('api_page.step1_label')}</h3>
						<button
							type="button"
							class="btn btn-sm btn-outline"
							onclick={() => copySnippet('parse', parseSnippet)}
						>
							{copiedTarget === 'parse' ? $_('api_page.copied') : $_('api_page.copy_code')}
						</button>
					</div>
					<pre class="bg-base-200 overflow-x-auto rounded-lg p-4 text-sm"><code>{parseSnippet}</code
						></pre>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div class="mb-3 flex items-center justify-between gap-4">
						<h3 class="text-lg font-bold">{$_('api_page.step2_label')}</h3>
						<button
							type="button"
							class="btn btn-sm btn-outline"
							onclick={() => copySnippet('score', scoreSnippet)}
						>
							{copiedTarget === 'score' ? $_('api_page.copied') : $_('api_page.copy_code')}
						</button>
					</div>
					<pre class="bg-base-200 overflow-x-auto rounded-lg p-4 text-sm"><code>{scoreSnippet}</code
						></pre>
				</div>
			</div>
		</div>

		<div class="mt-14">
			<h3 class="mb-6 text-center text-2xl font-bold">{$_('api_page.endpoints_title')}</h3>
			<div class="bg-base-100 border-base-300 overflow-x-auto rounded-xl border">
				<table class="table">
					<tbody>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">POST /v1/parse_text</td>
							<td>{$_('api_page.endpoint_parse')}</td>
						</tr>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">POST /v1/green-score</td>
							<td>{$_('api_page.endpoint_score')}</td>
						</tr>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">
								GET /v1/ingredients · /origins · /labels · /countries · /units
							</td>
							<td>{$_('api_page.endpoint_taxonomies')}</td>
						</tr>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">GET /v1/convert-quantity</td
							>
							<td>{$_('api_page.endpoint_convert')}</td>
						</tr>
					</tbody>
				</table>
			</div>
		</div>
	</div>
</section>

<section class="bg-primary text-primary-content px-6 py-16 text-center">
	<div class="mx-auto max-w-3xl">
		<h2 class="mb-4 text-3xl font-extrabold">{$_('api_page.cta_bottom_title')}</h2>
		<p class="text-primary-content/85 mb-8 text-lg leading-relaxed">
			{$_('api_page.cta_bottom_desc')}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a
				href="https://github.com/openfoodfacts/score-my-recipe"
				target="_blank"
				rel="noopener noreferrer"
				class="btn btn-secondary btn-lg"
			>
				{$_('api_page.cta_github')}
			</a>
			<a
				href={resolve('/partners')}
				class="btn btn-outline border-primary-content/40 text-primary-content hover:bg-primary-content hover:text-primary btn-lg"
			>
				{$_('api_page.cta_support')}
			</a>
		</div>
	</div>
</section>
