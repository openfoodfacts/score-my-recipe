<script lang="ts">
	import '../app.css';
	import '@fontsource-variable/plus-jakarta-sans';
	import { onMount } from 'svelte';
	import type { LayoutProps } from './$types';
	import Navbar from '$lib/ui/Navbar.svelte';
	import Footer from '$lib/ui/Footer.svelte';
	import { navigating, page } from '$app/state';

	import { _ } from '$lib/i18n';
	import { Matomo } from '$lib/matomo';
	import { MATOMO_HOST, MATOMO_SITE_ID } from '$lib/const';
	import { savedRecipes } from '$lib/stores/savedRecipes.svelte';

	let { children }: LayoutProps = $props();

	// Saved recipes live in localStorage, so the store can only be loaded after
	// hydration. Doing it in the layout keeps the navbar link reactive across
	// client-side navigation.
	onMount(() => {
		savedRecipes.init();
	});

	/*
	 Publish the sticky navbar height as the CSS variable `--app-navbar-height`,
	 so in-page sticky headers (e.g. the ingredient table header) can offset
	 themselves below it with `top: var(--app-navbar-height)` instead of a
	 hard-coded value that would drift when the navbar wraps or changes.
	 Measured on mount and on every resize (the navbar wraps at breakpoints),
	 removed on teardown.
	*/
	$effect(() => {
		const navbar = document.querySelector<HTMLElement>('[data-sticky-header]');
		if (!navbar) return;
		const publish = () => {
			document.documentElement.style.setProperty('--app-navbar-height', `${navbar.offsetHeight}px`);
		};
		publish();
		const observer = new ResizeObserver(publish);
		observer.observe(navbar);
		return () => {
			observer.disconnect();
			document.documentElement.style.removeProperty('--app-navbar-height');
		};
	});

	const hostname = page.url.hostname;
</script>

<Matomo url={MATOMO_HOST} siteId={MATOMO_SITE_ID} doNotTrack disableCookies />

<svelte:head>
	<title>Open Food Facts for recipes</title>
	<meta name="description" content="Open Food Facts for recipes" />
	<meta name="viewport" content="width=device-width, initial-scale=1" />
</svelte:head>

<!-- progress bar when navigating between pages -->
{#if navigating.to != null}
	<progress class="progress progress-secondary fixed top-0 left-0 z-50 h-1 w-full rounded-none"
	></progress>
{/if}

<div class="bg-base-100 text-base-content min-h-screen font-sans">
	<!-- quick hack to identify staging and localhost -->
	{#if hostname === 'localhost' || hostname === 'ui.recipes.openfoodfacts.net'}
		<div
			style="background:repeating-linear-gradient( -30deg, white, orange 15px);text-wrap: nowrap;"
			class="p-1 text-center print:hidden"
		>
			<span>{(hostname === 'localhost' ? 'LOCALHOST - ' : 'STAGING - ').repeat(8)}</span>
		</div>
	{/if}
	<div class="print:hidden contents">
		<Navbar />
	</div>
	<div class="w-full">
		{@render children?.()}
	</div>
</div>

<div class="print:hidden">
	<Footer />
</div>
