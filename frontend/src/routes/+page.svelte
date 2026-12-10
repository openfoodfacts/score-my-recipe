<script lang="ts">
	import { resolve } from '$app/paths';
	import { _ } from '$lib/i18n';
	import { offLinks } from '$lib/offLink';
	import recipeGreenScoreImg from '$lib/assets/illustrations/recipe-green-score.svg';
	import canteenManagerImg from '$lib/assets/illustrations/canteen-recipe-manager.svg';
	import ingredientAnalysisImg from '$lib/assets/illustrations/ingredient-quantity-analysis.svg';
</script>

<svelte:head>
	<title>{$_('homepage.title')}</title>
</svelte:head>

<section class="relative overflow-hidden px-6 py-20 lg:py-32">
	<div
		class="bg-primary/10 absolute top-0 right-0 -mt-20 -mr-20 h-96 w-96 rounded-full opacity-60 blur-3xl"
	></div>
	<div
		class="bg-secondary/20 absolute bottom-0 left-0 -mb-20 -ml-20 h-80 w-80 rounded-full opacity-50 blur-3xl"
	></div>

	<div
		class="animate-in fade-in slide-in-from-bottom-8 relative z-10 mx-auto max-w-4xl text-center duration-1000"
	>
		<div
			class="badge badge-outline badge-lg border-primary text-primary bg-base-100 mb-8 gap-2 px-4 py-4 text-sm font-bold shadow-sm"
		>
			<span aria-hidden="true">*</span>
			{$_('homepage.badge', {
				default: 'The open-source tool for environmental assessment of recipes'
			})}
		</div>
		<h1 class="mb-8 text-5xl leading-[1.1] font-extrabold md:text-6xl">
			{$_('homepage.hero_title', { default: 'Calculate the environmental impact of your recipes' })}
			<br />
			<span class="text-primary"
				>{$_('homepage.hero_title_highlight', { default: 'in real time.' })}</span
			>
		</h1>
		<p class="text-base-content/70 mx-auto mb-12 max-w-2xl text-xl leading-relaxed font-medium">
			{$_('homepage.hero_description', {
				default:
					'Come with your existing recipes. Our tool adapts to what you have and instantly calculates the Green-Score and helps you move towards more sustainable menus.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a href={resolve('/add')} class="btn btn-primary btn-lg">
				{$_('homepage.cta_recipe_calculator', { default: 'Open the recipe calculator' })}
			</a>
			<a href={`${offLinks.website}/green-score`} class="btn btn-outline btn-lg">
				{$_('navbar.methodology', { default: 'About the Green-Score' })}
			</a>
		</div>
		<div class="mx-auto mt-14 max-w-2xl">
			<img
				src={recipeGreenScoreImg}
				alt={$_('homepage.illustration_recipe_score_alt', {
					default:
						'Illustration showing a recipe card and cooking pot evaluated with a Green-Score A badge'
				})}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>
	</div>
</section>

<section class="bg-base-100 border-base-300 border-t px-6 py-24">
	<div class="mx-auto max-w-6xl">
		<div class="mb-16 text-center">
			<h2 class="mb-4 text-3xl font-extrabold">{$_('homepage.section2_title')}</h2>
			<p class="text-base-content/70 text-lg font-medium">{$_('homepage.section2_description')}</p>
		</div>

		<div class="grid gap-12 md:grid-cols-3">
			<div class="text-center">
				<div
					class="bg-base-200 text-primary mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl text-3xl font-bold"
				>
					1
				</div>
				<h3 class="mb-3 text-xl font-bold">{$_('homepage.feature1_title')}</h3>
				<p class="text-base-content/70 leading-relaxed font-medium">
					{$_('homepage.feature1_description')}
				</p>
			</div>

			<div class="text-center">
				<div
					class="bg-success/15 text-success mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl text-3xl font-bold"
				>
					2
				</div>
				<h3 class="mb-3 text-xl font-bold">{$_('homepage.feature2_title')}</h3>
				<p class="text-base-content/70 leading-relaxed font-medium">
					{$_('homepage.feature2_description')}
				</p>
			</div>

			<div class="text-center">
				<div
					class="bg-info/15 text-info mx-auto mb-6 flex h-16 w-16 items-center justify-center rounded-2xl text-3xl font-bold"
				>
					3
				</div>
				<h3 class="mb-3 text-xl font-bold">{$_('homepage.feature3_title')}</h3>
				<p class="text-base-content/70 leading-relaxed font-medium">
					{$_('homepage.feature3_description')}
				</p>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<div class="mb-12 text-center">
			<h2 class="text-3xl font-extrabold">
				{$_('homepage.audiences_title', { default: 'Tailored to your kitchen and your stack' })}
			</h2>
		</div>

		<div class="grid gap-8 md:grid-cols-2">
			<div class="card bg-base-100 border-base-300 overflow-hidden border shadow-sm">
				<figure class="bg-base-200/50 px-6 pt-6">
					<img
						src={canteenManagerImg}
						alt={$_('cantines.illustration_manager_alt', {
							default:
								'Illustration of a canteen chef and recipe manager viewing a recipe Green-Score A on a tablet'
						})}
						class="w-full rounded-xl"
					/>
				</figure>
				<div class="card-body justify-between gap-4">
					<div>
						<h3 class="card-title mb-2 text-2xl font-bold">
							{$_('homepage.audience_cantines_title', {
								default: 'Collective catering & Canteens'
							})}
						</h3>
						<p class="text-base-content/75 leading-relaxed">
							{$_('homepage.audience_cantines_desc', {
								default:
									'Calculate the Green-Score of your menus, test ingredient swaps in real time, and share transparent environmental scores with diners and parents.'
							})}
						</p>
					</div>
					<div class="card-actions">
						<a href={resolve('/cantines')} class="btn btn-outline">
							{$_('homepage.audience_cantines_cta', { default: 'Explore for canteens' })}
						</a>
					</div>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 overflow-hidden border shadow-sm">
				<figure class="bg-base-200/50 px-6 pt-6">
					<img
						src={ingredientAnalysisImg}
						alt={$_('api_page.illustration_analysis_alt', {
							default:
								'Illustration of a magnifying glass and kitchen scale analyzing recipe text into structured ingredients, weights, origins, and organic labels'
						})}
						class="w-full rounded-xl"
					/>
				</figure>
				<div class="card-body justify-between gap-4">
					<div>
						<h3 class="card-title mb-2 text-2xl font-bold">
							{$_('homepage.audience_api_title', { default: 'Startups, FoodTech & Publishers' })}
						</h3>
						<p class="text-base-content/75 leading-relaxed">
							{$_('homepage.audience_api_desc', {
								default:
									'Integrate an open, neutral recipe Green-Score engine into your app, SaaS, or recipe database—free and open source.'
							})}
						</p>
					</div>
					<div class="card-actions">
						<a href={resolve('/api')} class="btn btn-outline">
							{$_('homepage.audience_api_cta', { default: 'Explore the Recipes API' })}
						</a>
					</div>
				</div>
			</div>
		</div>
		<section class="bg-base-200 border-base-300 border-t px-6 py-16">
			<div class="mx-auto max-w-3xl text-center">
				<p class="text-base-content/70 mb-8 text-lg leading-relaxed font-medium">
					{$_('homepage.community_description', {
						default:
							'Score My Recipe is built with the vibrant Open Food Facts community: volunteers, researchers and food lovers who share their time and knowledge to make food information more transparent for everyone.'
					})}
				</p>
				<a href="/partners" target="_blank" rel="noopener" class="btn btn-secondary">
					{$_('navbar.join_community', { default: 'Join the community' })}
				</a>
			</div>
		</section>
	</div>
</section>

<footer class="bg-primary text-primary-content px-6 py-12 text-center">
	<div class="mx-auto flex max-w-4xl flex-col items-center">
		<p class="text-primary-content/80 mb-3 font-medium">{$_('homepage.footer_text')}</p>
		<div
			class="badge badge-outline border-primary-content/30 text-primary-content mb-6 px-4 py-4 text-sm font-semibold"
		>
			{$_('homepage.footer_badge')}
		</div>
		<a
			href="https://github.com/openfoodfacts/score-my-recipe/"
			class="text-primary-content font-bold hover:underline">{$_('homepage.footer_github_link')}</a
		>
	</div>
</footer>
