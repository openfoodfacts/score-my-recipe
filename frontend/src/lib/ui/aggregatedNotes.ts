/**
 * Aggregated ingredient notes shown under the green-score.
 *
 * Some per-ingredient notes explain that a modifier defaulted because of a
 * missing/unknown origin. Reporting them once per ingredient is noisy, so they
 * are grouped by note type: one line per type, with the recipe-level message
 * followed by the names of the affected ingredients in parentheses,
 * e.g. "EPI modifier: no origin provided, defaulting to world (Carrot, Onion)".
 *
 * `notes.distance.no_country` is recipe-wide (every scorable ingredient carries
 * it when no country was selected), so it is not aggregated here:
 * :func:`getNoCountryNoteMessage` renders it as a single line instead.
 */
import type { components } from '../../api-schema';

type Note = components['schemas']['Note'];

/** Note types aggregated under the score, in display order. */
export const AGGREGATED_NOTE_IDS = [
	'notes.epi.no_origin',
	'notes.epi.label_bonus',
	'notes.distance.no_origin',
	'notes.distance.not_found'
] as const;

type AggregatedNoteId = (typeof AGGREGATED_NOTE_IDS)[number];

/** A line of additional info: the note message plus the affected ingredient names. */
export type AggregatedNote = {
	/** The note type (message id). */
	id: AggregatedNoteId;
	/** The recipe-level message (already translated by the backend). */
	message: string;
	/** Names of the affected ingredients, in editor order. */
	ingredientNames: string[];
};

/**
 * Aggregate the ingredient notes into one line per note type.
 *
 * `ingredientsNotes` is keyed by ingredient id; `ingredientNames` maps those ids
 * to display names (the editor's ingredient names). Ids missing from the map
 * (e.g. an ingredient deleted after the computation) are ignored. A type is
 * omitted when no known ingredient carries it.
 *
 * @param ingredientsNotes - Per-ingredient notes from the green-score response.
 * @param ingredientNames - Map of ingredient id to display name.
 * @returns One entry per present note type, in `AGGREGATED_NOTE_IDS` order.
 */
export function getAggregatedNotes(
	ingredientsNotes: Record<string, Note[]> | null | undefined,
	ingredientNames: Map<string, string>
): AggregatedNote[] {
	// Collect, per note type and message, the known ingredient names (deduplicated)
	const names = new Map<string, string[]>();
	const messages = new Map<string, string>();
	for (const [ingredientId, notes] of Object.entries(ingredientsNotes ?? {})) {
		const name = ingredientNames.get(ingredientId);
		if (name === undefined) continue;
		for (const note of notes) {
			if (!(AGGREGATED_NOTE_IDS as readonly string[]).includes(note.id)) continue;
			const id = note.id as AggregatedNoteId;
			const noteKey = JSON.stringify([id, note.message]);
			if (note.message && !messages.has(noteKey)) messages.set(noteKey, note.message);
			const list = names.get(noteKey) ?? [];
			if (!list.includes(name)) list.push(name);
			names.set(noteKey, list);
		}
	}

	const result: AggregatedNote[] = [];
	for (const noteKey of names.keys()) {
		const ingredientNamesForType = names.get(noteKey);
		const message = messages.get(noteKey);
		if (!ingredientNamesForType?.length || !message) continue;
		const [id] = JSON.parse(noteKey) as [AggregatedNoteId, string];
		result.push({ id, message, ingredientNames: ingredientNamesForType });
	}
	return result;
}

/**
 * Message of the recipe-wide "no country" distance note, if any ingredient
 * carries it.
 *
 * Returns only the first message (the backend sends the same one for every
 * ingredient), so the caller can show a single line without listing ingredients.
 *
 * @param ingredientsNotes - Per-ingredient notes from the green-score response.
 * @returns The note message, or null when the recipe had a country (or no score).
 */
export function getNoCountryNoteMessage(
	ingredientsNotes: Record<string, Note[]> | null | undefined
): string | null {
	for (const notes of Object.values(ingredientsNotes ?? {})) {
		const note = notes.find((n) => n.id === 'notes.distance.no_country');
		if (note?.message) return note.message;
	}
	return null;
}
