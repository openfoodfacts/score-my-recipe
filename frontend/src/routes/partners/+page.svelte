<script lang="ts">
	import { resolve } from '$app/paths';
	import { _ } from '$lib/i18n';
	import multiScoresImg from '$lib/assets/illustrations/recipe-multi-scores.svg';
</script>

<svelte:head>
	<title
		>{$_('partners.title', {
			default: 'Support the Commons - Score My Recipe - Open Food Facts'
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
			{$_('partners.badge', {
				default: 'Open Food Facts • French Non-Profit (Association loi 1901)'
			})}
		</div>
		<h1 class="mb-8 text-4xl leading-[1.1] font-extrabold md:text-6xl">
			{$_('partners.hero_title', { default: 'Support the Score My Recipe Commons' })} <br />
			<span class="text-primary"
				>{$_('partners.hero_highlight', { default: 'and help steer its future.' })}</span
			>
		</h1>
		<p
			class="text-base-content/75 mx-auto mb-12 max-w-2xl text-lg leading-relaxed font-medium md:text-xl"
		>
			{$_('partners.hero_description', {
				default:
					'Score My Recipe is a free, open-source digital commons carried by Open Food Facts (association loi 1901). If you like and use it, consider recurring support to keep this infrastructure open, neutral, and thriving.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a
				href="https://donate.openfoodfacts.org/"
				target="_blank"
				rel="noopener noreferrer"
				class="btn btn-primary btn-lg"
			>
				{$_('partners.cta_donate', { default: 'Support Open Food Facts' })}
			</a>
			<a href={resolve('/add')} class="btn btn-outline btn-lg">
				{$_('partners.cta_try', { default: 'Try the calculator' })}
			</a>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-5xl">
		<h2 class="mb-14 text-center text-3xl font-extrabold">
			{$_('partners.who_title', { default: 'Who can support the Commons?' })}
		</h2>

		<div class="grid gap-8 md:grid-cols-2">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-2xl font-bold">
						{$_('partners.startup_title', { default: 'Startups & FoodTech' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('partners.startup_desc', {
							default:
								'You use the Green-Score API in your app, media platform, or SaaS. Recurring support helps sustain the open API, keep taxonomies up to date, and fund ongoing maintenance.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<h3 class="card-title text-2xl font-bold">
						{$_('partners.collectivity_title', { default: 'Territorial Collectivities' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('partners.collectivity_desc', {
							default:
								'Municipalities, regions, and central kitchens using Score My Recipe for collective catering can provide recurring support to accelerate public-interest food transition tools.'
						})}
					</p>
				</div>
			</div>
		</div>

		<div class="card bg-base-100 border-primary/30 mt-8 border-2 shadow-sm">
			<div class="card-body text-center">
				<h3 class="mb-2 text-2xl font-bold">
					{$_('partners.steer_title', { default: 'Supporters help steer the Commons' })}
				</h3>
				<p class="text-base-content/80 mx-auto max-w-3xl leading-relaxed">
					{$_('partners.steer_desc', {
						default:
							"Recurring supporters of the commons don't just fund hosting—they take part in steering priorities, sharing field needs, and shaping the public roadmap alongside Open Food Facts."
					})}
				</p>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-100 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<div class="mx-auto mb-12 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">
				{$_('partners.roadmap_title', { default: "What we're considering next" })}
			</h2>
			<p class="text-base-content/70 text-lg font-medium">
				{$_('partners.roadmap_subtitle', {
					default:
						'Today Score My Recipe focuses on the Green-Score. With community and partner support, we are considering expanding to:'
				})}
			</p>
		</div>

		<div class="mx-auto mb-12 max-w-2xl">
			<img
				src={multiScoresImg}
				alt={$_('partners.illustration_multi_scores_alt', {
					default:
						'Illustration of a recipe scored with Green-Score as primary indicator alongside Nutri-Score, NOVA, and EU Organic addendums'
				})}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>

		<div class="grid gap-8 md:grid-cols-3">
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('partners.roadmap_nutriscore', { default: 'Nutri-Score' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('partners.roadmap_nutriscore_desc', {
							default:
								'Evaluate the nutritional quality of recipes alongside their environmental footprint.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('partners.roadmap_nova', { default: 'Ultra-processing (NOVA)' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('partners.roadmap_nova_desc', {
							default: 'Surface processing levels of ingredients and prepared dishes.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-200/60 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('partners.roadmap_more', { default: 'And possibly more' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('partners.roadmap_more_desc', {
							default:
								'Additional public-interest indicators co-prioritized with supporters of the commons.'
						})}
					</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-primary text-primary-content px-6 py-16 text-center">
	<div class="mx-auto max-w-3xl">
		<h2 class="mb-4 text-3xl font-extrabold">
			{$_('partners.cta_bottom_title', { default: 'Keep food transparency open to everyone' })}
		</h2>
		<p class="text-primary-content/85 mb-8 text-lg leading-relaxed">
			{$_('partners.cta_bottom_desc', {
				default:
					'Every recurring contribution to the Open Food Facts association (loi 1901) strengthens an independent, open-source alternative for kitchens, canteens, and developers.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a
				href="https://donate.openfoodfacts.org/"
				target="_blank"
				rel="noopener noreferrer"
				class="btn btn-secondary btn-lg"
			>
				{$_('partners.cta_donate', { default: 'Support Open Food Facts' })}
			</a>
		</div>
	</div>
</section>
