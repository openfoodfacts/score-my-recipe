<script lang="ts">
	import { env } from '$env/dynamic/public';
	import { resolve } from '$app/paths';
	import { _ } from '$lib/i18n';
	import ingredientAnalysisImg from '$lib/assets/illustrations/ingredient-quantity-analysis.svg';

	// When no host is configured, the copied command requires the reader to supply one.
	const recipeApiHost =
		env.PUBLIC_RECIPE_API_URL?.replace(/\/+$/, '') ||
		'${RECIPE_API_URL:?Set RECIPE_API_URL to your recipe API base URL}';

	const parseSnippet = `curl -X POST "${recipeApiHost}/v1/parse_text" \\
  -H "Content-Type: application/json" \\
  -d '{
    "text": "200g de lentilles bio origine France\\n400g de tomates\\n30g de beurre",
    "lang": "fr"
  }'`;

	const scoreSnippet = `curl -X POST "${recipeApiHost}/v1/green-score" \\
  -H "Content-Type: application/json" \\
  -d '{
    "ingredients": [
      {
        "id": "1",
        "name": "lentilles",
        "weight": 200,
        "codifiedIngredient": { "id": "en:lentils", "label": "lentil", "isInTaxonomy": true },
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
	<title
		>{$_('api_page.title', {
			default: 'Recipes Green-Score API for Startups & Platforms - Open Food Facts'
		})}</title
	>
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
			{$_('api_page.badge', { default: 'Free & Open Source REST API • AGPL-3.0 • OpenAPI' })}
		</div>
		<h1 class="mb-8 text-4xl leading-[1.1] font-extrabold md:text-6xl">
			{$_('api_page.hero_title', { default: 'Add the recipe Green-Score to your product' })} <br />
			<span class="text-primary"
				>{$_('api_page.hero_highlight', { default: 'in a few API calls.' })}</span
			>
		</h1>
		<p
			class="text-base-content/75 mx-auto mb-12 max-w-2xl text-lg leading-relaxed font-medium md:text-xl"
		>
			{$_('api_page.hero_description', {
				default:
					'Compute an A+ to F Green-Score for any recipe through a neutral, open-source infrastructure—supported by Agribalyse (ADEME/INRAE) and Open Food Facts taxonomies.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a
				href="https://github.com/openfoodfacts/score-my-recipe/blob/main/docs/tutorial-integrate-green-score.md"
				target="_blank"
				rel="noopener noreferrer"
				class="btn btn-primary btn-lg"
			>
				{$_('api_page.cta_tutorial', { default: 'Read the API tutorial' })}
			</a>
			<a href={resolve('/add')} class="btn btn-outline btn-lg">
				{$_('api_page.cta_demo', { default: 'Try the live web app' })}
			</a>
		</div>
		<div class="mx-auto mt-14 max-w-2xl">
			<img
				src={ingredientAnalysisImg}
				alt={$_('api_page.illustration_analysis_alt', {
					default:
						'Illustration of a magnifying glass and kitchen scale analyzing recipe text into structured ingredients, weights, origins, and organic labels'
				})}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<h2 class="mb-14 text-center text-3xl font-extrabold">
			{$_('api_page.who_title', { default: 'Built for FoodTech, media & catering software' })}
		</h2>

		<div class="grid gap-8 md:grid-cols-3">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.who1_title', { default: 'FoodTech & meal-planning startups' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.who1_desc', {
							default:
								'Display a trusted, citizen-recognized Green-Score in your app instead of building and maintaining an LCA pipeline from scratch.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.who2_title', { default: 'Recipe media & publishers' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.who2_desc', {
							default:
								'Automatically compute the Green-Score of thousands of recipes in your database and help home cooks choose lower-impact meals.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.who3_title', { default: 'Catering software & B2B tools' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.who3_desc', {
							default:
								'Embed Green-Score calculation directly into procurement, technical sheets, and menu-planning workflows.'
						})}
					</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-100 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<h2 class="mb-14 text-center text-3xl font-extrabold">
			{$_('api_page.features_title', { default: 'Green-Score first, backed by open data' })}
		</h2>

		<div class="grid gap-8 md:grid-cols-2">
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.feature1_title', { default: 'Instant A+ to F Green-Score' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.feature1_desc', {
							default:
								'POST /v1/green-score returns the letter grade (A+ to F), numeric score (0–100), and detailed computation notes and warnings.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.feature2_title', { default: 'Free-text recipe parsing' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.feature2_desc', {
							default:
								'Send raw multilingual recipe text to POST /v1/parse_text and get structured ingredients, gram weights, units, labels, and origins.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.feature3_title', { default: 'Supported by Agribalyse & OFF taxonomies' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.feature3_desc', {
							default:
								'Grounded in public PEF/Agribalyse data with /v1/ingredients, /v1/origins, /v1/labels, /v1/units, and /v1/convert-quantity endpoints.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('api_page.feature4_title', { default: 'Neutral, open source & self-hostable' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('api_page.feature4_desc', {
							default:
								'FastAPI backend with Pydantic schemas, CORS enabled, and OpenAPI docs (/docs)—use it freely or self-host your own instance.'
						})}
					</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section id="quickstart" class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-5xl">
		<div class="mx-auto mb-12 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">
				{$_('api_page.quickstart_title', { default: 'API Overview' })}
			</h2>
			<p class="text-base-content/70 text-lg font-medium">
				{$_('api_page.quickstart_subtitle', {
					default:
						'Two endpoints cover the core workflow: parse raw text, then compute the Green-Score. Follow our step-by-step API tutorial for full integration details.'
				})}
			</p>
		</div>

		<div class="space-y-8">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div class="mb-3 flex items-center justify-between gap-4">
						<h3 class="text-lg font-bold">
							{$_('api_page.step1_label', { default: '1. Parse raw recipe text' })}
						</h3>
						<button
							type="button"
							class="btn btn-sm btn-outline"
							onclick={() => copySnippet('parse', parseSnippet)}
						>
							{copiedTarget === 'parse'
								? $_('api_page.copied', { default: 'Copied!' })
								: $_('api_page.copy_code', { default: 'Copy' })}
						</button>
					</div>
					<pre class="bg-base-200 overflow-x-auto rounded-lg p-4 text-sm"><code>{parseSnippet}</code
						></pre>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div class="mb-3 flex items-center justify-between gap-4">
						<h3 class="text-lg font-bold">
							{$_('api_page.step2_label', { default: '2. Compute Green-Score' })}
						</h3>
						<button
							type="button"
							class="btn btn-sm btn-outline"
							onclick={() => copySnippet('score', scoreSnippet)}
						>
							{copiedTarget === 'score'
								? $_('api_page.copied', { default: 'Copied!' })
								: $_('api_page.copy_code', { default: 'Copy' })}
						</button>
					</div>
					<pre class="bg-base-200 overflow-x-auto rounded-lg p-4 text-sm"><code>{scoreSnippet}</code
						></pre>
				</div>
			</div>
		</div>

		<div class="mt-14">
			<h3 class="mb-6 text-center text-2xl font-bold">
				{$_('api_page.endpoints_title', { default: 'Core Endpoints' })}
			</h3>
			<div class="bg-base-100 border-base-300 overflow-x-auto rounded-xl border">
				<table class="table">
					<tbody>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">POST /v1/parse_text</td>
							<td
								>{$_('api_page.endpoint_parse', {
									default:
										'Parse free-form recipe text into structured ingredients, weights, origins, and labels.'
								})}</td
							>
						</tr>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">POST /v1/green-score</td>
							<td
								>{$_('api_page.endpoint_score', {
									default:
										'Compute the Green-Score (A+ to F and 0–100) from structured ingredients.'
								})}</td
							>
						</tr>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">
								GET /v1/ingredients · /origins · /labels · /countries · /units
							</td>
							<td
								>{$_('api_page.endpoint_taxonomies', {
									default:
										'Autocomplete and validate ingredients, origins, labels, countries, and units.'
								})}</td
							>
						</tr>
						<tr>
							<td class="font-mono text-sm font-bold whitespace-nowrap">GET /v1/convert-quantity</td
							>
							<td
								>{$_('api_page.endpoint_convert', {
									default:
										'Convert culinary units (cups, spoons, items) to grams using ingredient density.'
								})}</td
							>
						</tr>
					</tbody>
				</table>
			</div>
		</div>
	</div>
</section>

<section class="bg-primary text-primary-content px-6 py-16 text-center">
	<div class="mx-auto max-w-3xl">
		<h2 class="mb-4 text-3xl font-extrabold">
			{$_('api_page.cta_bottom_title', { default: 'Build on an open food commons' })}
		</h2>
		<p class="text-primary-content/85 mb-8 text-lg leading-relaxed">
			{$_('api_page.cta_bottom_desc', {
				default:
					'Follow our integration tutorial on GitHub, or support the Open Food Facts Commons to help steer new indicators like Nutri-Score and Ultra-processing.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a
				href="https://github.com/openfoodfacts/score-my-recipe"
				target="_blank"
				rel="noopener noreferrer"
				class="btn btn-secondary btn-lg"
			>
				{$_('api_page.cta_github', { default: 'View on GitHub' })}
			</a>
			<a
				href={resolve('/partners')}
				class="btn btn-outline border-primary-content/40 text-primary-content hover:bg-primary-content hover:text-primary btn-lg"
			>
				{$_('api_page.cta_support', { default: 'Support the Commons' })}
			</a>
		</div>
	</div>
</section>
