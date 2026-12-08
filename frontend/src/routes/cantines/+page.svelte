<script lang="ts">
	import { resolve } from '$app/paths';
	import { _ } from '$lib/i18n';
	import GreenScore from '$lib/ui/GreenScore.svelte';
	import canteenManagerImg from '$lib/assets/illustrations/canteen-recipe-manager-woman.svg';
	import schoolMenuImg from '$lib/assets/illustrations/school-canteen-menu.svg';
</script>

<svelte:head>
	<title>{$_('cantines.title')}</title>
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
			{$_('cantines.badge')}
		</div>
		<h1 class="mb-8 text-4xl leading-[1.1] font-extrabold md:text-6xl">
			{$_('cantines.hero_title')} <br />
			<span class="text-primary">{$_('cantines.hero_highlight')}</span>
		</h1>
		<p
			class="text-base-content/75 mx-auto mb-12 max-w-2xl text-lg leading-relaxed font-medium md:text-xl"
		>
			{$_('cantines.hero_description')}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a href={resolve('/add')} class="btn btn-primary btn-lg">
				{$_('cantines.cta_calculator')}
			</a>
			<a href={resolve('/api')} class="btn btn-outline btn-lg">
				{$_('cantines.cta_api')}
			</a>
		</div>
		<div class="mx-auto mt-14 max-w-2xl">
			<img
				src={canteenManagerImg}
				alt={$_('cantines.illustration_manager_alt')}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<div class="mx-auto mb-16 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">{$_('cantines.pain_title')}</h2>
			<p class="text-base-content/70 text-lg font-medium">{$_('cantines.pain_subtitle')}</p>
		</div>

		<div class="grid gap-8 md:grid-cols-3">
			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div
						class="bg-primary/10 text-primary mb-4 flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold"
					>
						1
					</div>
					<h3 class="card-title text-xl font-bold">{$_('cantines.pain1_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.pain1_desc')}</p>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div
						class="bg-success/15 text-success mb-4 flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold"
					>
						2
					</div>
					<h3 class="card-title text-xl font-bold">{$_('cantines.pain2_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.pain2_desc')}</p>
				</div>
			</div>

			<div class="card bg-base-100 border-base-300 border shadow-sm">
				<div class="card-body">
					<div
						class="bg-info/15 text-info mb-4 flex h-12 w-12 items-center justify-center rounded-xl text-xl font-bold"
					>
						3
					</div>
					<h3 class="card-title text-xl font-bold">{$_('cantines.pain3_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.pain3_desc')}</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-100 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-5xl">
		<div class="mx-auto mb-12 max-w-3xl text-center">
			<h2 class="mb-4 text-3xl font-extrabold">{$_('cantines.swap_title')}</h2>
			<p class="text-base-content/70 text-lg font-medium">{$_('cantines.swap_subtitle')}</p>
		</div>

		<div class="grid items-stretch gap-8 md:grid-cols-2">
			<div class="card bg-base-200/70 border-base-300 border">
				<div class="card-body items-center text-center">
					<span class="badge badge-outline mb-2 font-semibold"
						>{$_('cantines.swap_before_label')}</span
					>
					<h3 class="text-xl font-bold">{$_('cantines.swap_before_name')}</h3>
					<p class="text-base-content/70 mb-4 text-sm">{$_('cantines.swap_before_note')}</p>
					<GreenScore letterGrade="D" numericScore={38.5} />
				</div>
			</div>

			<div class="card bg-base-200/70 border-success/40 border-2">
				<div class="card-body items-center text-center">
					<span class="badge badge-success badge-outline mb-2 font-semibold">
						{$_('cantines.swap_after_label')}
					</span>
					<h3 class="text-xl font-bold">{$_('cantines.swap_after_name')}</h3>
					<p class="text-base-content/70 mb-4 text-sm">{$_('cantines.swap_after_note')}</p>
					<GreenScore letterGrade="B" numericScore={72.4} />
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-base-200/60 border-base-300 border-t px-6 py-20">
	<div class="mx-auto max-w-6xl">
		<div class="mb-14 text-center">
			<h2 class="text-3xl font-extrabold">{$_('cantines.benefits_title')}</h2>
		</div>

		<div class="mx-auto mb-12 max-w-2xl">
			<img
				src={schoolMenuImg}
				alt={$_('cantines.illustration_school_menu_alt')}
				class="border-base-300 w-full rounded-2xl border shadow-sm"
			/>
		</div>

		<div class="grid gap-8 md:grid-cols-2">
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('cantines.benefit1_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.benefit1_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('cantines.benefit2_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.benefit2_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('cantines.benefit3_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.benefit3_desc')}</p>
				</div>
			</div>
			<div class="card bg-base-100 border-base-300 border">
				<div class="card-body">
					<h3 class="card-title text-xl font-bold">{$_('cantines.benefit4_title')}</h3>
					<p class="text-base-content/75 leading-relaxed">{$_('cantines.benefit4_desc')}</p>
				</div>
			</div>
		</div>
	</div>
</section>

<section class="bg-primary text-primary-content px-6 py-16 text-center">
	<div class="mx-auto max-w-3xl">
		<h2 class="mb-4 text-3xl font-extrabold">{$_('cantines.cta_bottom_title')}</h2>
		<p class="text-primary-content/85 mb-8 text-lg leading-relaxed">
			{$_('cantines.cta_bottom_desc')}
		</p>
		<div class="flex flex-wrap items-center justify-center gap-4">
			<a href={resolve('/add')} class="btn btn-secondary btn-lg">
				{$_('cantines.cta_calculator')}
			</a>
			<a
				href={resolve('/partners')}
				class="btn btn-outline border-primary-content/40 text-primary-content hover:bg-primary-content hover:text-primary btn-lg"
			>
				{$_('cantines.cta_support')}
			</a>
		</div>
	</div>
</section>
