<script lang="ts">
	import { resolve } from '$app/paths';
	import { _ } from '$lib/i18n';
	import GreenScore from '$lib/ui/GreenScore.svelte';
	import canteenManagerImg from '$lib/assets/illustrations/canteen-recipe-manager-woman.svg';
	import schoolMenuImg from '$lib/assets/illustrations/school-canteen-menu.svg';
</script>

<svelte:head>
	<title
		>{$_('cantines.title', {
			default: 'Green-Score for Canteens & Collective Catering - Open Food Facts'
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
			{$_('cantines.badge', { default: 'ADEME Call for Commons • Collective Catering' })}
		</div>
		<h1 class="mb-8 text-4xl leading-[1.1] font-extrabold md:text-6xl">
			{$_('cantines.hero_title', {
				default: 'Measure and improve the Green-Score of your canteen menus'
			})} <br />
			<span class="text-primary"
				>{$_('cantines.hero_highlight', { default: 'without an LCA engineering degree.' })}</span
			>
		</h1>
		<p
			class="text-base-content/75 mx-auto mb-12 max-w-2xl text-lg leading-relaxed font-medium md:text-xl"
		>
			{$_('cantines.hero_description', {
				default:
					'A free, open-source digital commons from Open Food Facts. Give your chefs, dietitians, and central kitchens an instant way to compute the Green-Score (A+ to F) of every dish and test lower-impact alternatives.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a href={resolve('/add')} class="btn btn-primary btn-lg">
				{$_('cantines.cta_calculator', { default: 'Try the recipe calculator' })}
			</a>
			<a href={resolve('/api')} class="btn btn-outline btn-lg">
				{$_('cantines.cta_api', { default: 'Connect your tools via API' })}
			</a>
		</div>
		<div class="mx-auto mt-14 max-w-2xl">
			<img
				src={canteenManagerImg}
				alt={$_('cantines.illustration_manager_alt', {
					default:
						'Illustration of a canteen chef and recipe manager viewing a recipe Green-Score A on a tablet'
				})}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<div class="mx-auto mb-16 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">
				{$_('cantines.pain_title', {
					default: 'Why collective catering needs an open digital commons'
				})}
			</h2>
			<p class="text-base-content/70 text-lg font-medium">
				{$_('cantines.pain_subtitle', {
					default:
						"Life Cycle Assessment (LCA) is an engineer's job, not a cook's. Until now, only large catering groups could afford consultants or heavy proprietary tools."
				})}
			</p>
		</div>

		<div class="grid gap-8 md:grid-cols-3">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div
						class="bg-primary/10 text-primary mb-4 flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold"
					>
						1
					</div>
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.pain1_title', { default: 'No time for gram-by-gram spreadsheets' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.pain1_desc', {
							default:
								'Paste your existing technical sheets or ingredient lists as they are. Score My Recipe recognizes ingredients, quantities, labels, and origins automatically.'
						})}
					</p>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div
						class="bg-success/15 text-success mb-4 flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold"
					>
						2
					</div>
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.pain2_title', { default: 'Real-time eco-design' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.pain2_desc', {
							default:
								"Test ingredient substitutions on the fly: replace 30% of beef with lentils, switch to seasonal produce or organic labels, and immediately see your dish's Green-Score move from D to B."
						})}
					</p>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div
						class="bg-info/15 text-info mb-4 flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold"
					>
						3
					</div>
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.pain3_title', {
							default: 'Transparent Green-Score backed by Agribalyse / PEF'
						})}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.pain3_desc', {
							default:
								"An A+ to F Green-Score already recognized by millions of citizens, grounded in ADEME & INRAE's public Agribalyse / PEF reference data."
						})}
					</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-100 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-5xl">
		<div class="mx-auto mb-12 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">
				{$_('cantines.swap_title', { default: 'See eco-design in action' })}
			</h2>
			<p class="text-base-content/70 text-lg font-medium">
				{$_('cantines.swap_subtitle', {
					default:
						'Gaining a few Green-Score points on each plate across thousands of daily meals avoids tonnes of CO₂ without sacrificing taste or margin.'
				})}
			</p>
		</div>

		<div class="grid items-stretch gap-8 md:grid-cols-2">
			<div class="card bg-base-200/70 border-base-300 border">
				<div class="card-body items-center text-center">
					<span class="badge badge-outline mb-2 font-semibold"
						>{$_('cantines.swap_before_label', { default: 'Classic recipe' })}</span
					>
					<h3 class="text-xl font-bold">
						{$_('cantines.swap_before_name', { default: 'Traditional Beef Bolognese' })}
					</h3>
					<p class="text-base-content/70 mb-4 text-sm">
						{$_('cantines.swap_before_note', { default: '100% beef, off-season tomatoes' })}
					</p>
					<GreenScore letterGrade="D" numericScore={38.5} />
				</div>
			</div>

			<div class="card bg-base-200/70 border-success/40 border-2">
				<div class="card-body items-center text-center">
					<span class="badge badge-success badge-outline mb-2 font-semibold">
						{$_('cantines.swap_after_label', { default: 'Eco-designed recipe' })}
					</span>
					<h3 class="text-xl font-bold">
						{$_('cantines.swap_after_name', { default: '30% Lentil & Beef Bolognese' })}
					</h3>
					<p class="text-base-content/70 mb-4 text-sm">
						{$_('cantines.swap_after_note', {
							default: '70% beef + 30% French lentils, seasonal & organic'
						})}
					</p>
					<GreenScore letterGrade="B" numericScore={72.4} />
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<div class="mb-14 text-center">
			<h2 class="text-3xl font-extrabold">
				{$_('cantines.benefits_title', {
					default: 'Designed for municipalities, central kitchens & dietitians'
				})}
			</h2>
		</div>

		<div class="mx-auto mb-12 max-w-2xl">
			<img
				src={schoolMenuImg}
				alt={$_('cantines.illustration_school_menu_alt', {
					default:
						'Illustration of a parent and child looking at a canteen menu board displaying a Green-Score A in front of a school'
				})}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>

		<div class="grid gap-8 md:grid-cols-2">
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.benefit1_title', { default: 'Spot high-impact ingredients' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.benefit1_desc', {
							default:
								"Quickly identify which ingredients drive a recipe's environmental footprint and compare alternatives before finalizing seasonal menus."
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.benefit2_title', { default: 'Nutrition + Environment together' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.benefit2_desc', {
							default:
								'Co-designed with municipal dietitians and quality managers—with Nutri-Score and Ultra-processing (NOVA) also being considered for future releases.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.benefit3_title', { default: 'Open API for your management software' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.benefit3_desc', {
							default:
								'Connect your existing production and menu-planning software to score technical sheets automatically, with zero vendor lock-in.'
						})}
					</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">
						{$_('cantines.benefit4_title', { default: 'Join the Community of Practice' })}
					</h3>
					<p class="text-base-content/75 leading-relaxed">
						{$_('cantines.benefit4_desc', {
							default:
								'Co-build the roadmap with chefs, municipalities (AGORES network), and public actors through Open Food Facts and ADEME workshops.'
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
			{$_('cantines.cta_bottom_title', {
				default: 'Ready to test the Green-Score on your canteen menus?'
			})}
		</h2>
		<p class="text-primary-content/85 mb-8 text-lg leading-relaxed">
			{$_('cantines.cta_bottom_desc', {
				default:
					'Try the live calculator with one of your recipes, or support the Open Food Facts Commons to help steer future features.'
			})}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a href={resolve('/add')} class="btn btn-secondary btn-lg">
				{$_('cantines.cta_calculator', { default: 'Try the recipe calculator' })}
			</a>
			<a
				href={resolve('/partners')}
				class="btn btn-outline border-primary-content/40 text-primary-content hover:bg-primary-content hover:text-primary btn-lg"
			>
				{$_('cantines.cta_support', { default: 'Support the Commons' })}
			</a>
		</div>
	</div>
</section>
