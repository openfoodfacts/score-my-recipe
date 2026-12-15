/**
 * Label notes shown in the recipe summary table.
 *
 * The backend reports, per ingredient, labels that did not contribute to the
 * Green-Score (`notes.label_not_scored`) or whose bonus does not apply to the
 * ingredient type (`notes.label_restricted`). Each note carries the label's
 * localized name in `params.label` and a ready-to-display message.
 *
 * The summary table shows the affected label name in grey with the message as a
 * tooltip. When several notes concern the same label for an ingredient
 * (e.g. two restrictions), they are merged into a single map entry with the
 * distinct messages joined, so the label appears only once.
 */
import type { components } from '../../api-schema';

type Note = components['schemas']['Note'];

/** Note ids displayed as a grey label in the summary table. */
const LABEL_NOTE_IDS = ['notes.label_not_scored', 'notes.label_restricted'] as const;

/**
 * Map each labelled note to its label name, accumulating distinct messages.
 *
 * Only label notes are kept. The map is keyed by label name, so a label
 * affected by several notes (e.g. two restrictions) appears once with all its
 * messages. Notes without a label name are skipped.
 *
 * @param notes - The per-ingredient notes (from `ingredientsNotes[id]`).
 * @returns A map of label name to the messages explaining why it is greyed.
 */
export function getLabelNoteMessages(notes: Note[] | undefined | null): Map<string, string[]> {
	const byLabel = new Map<string, string[]>();
	for (const note of notes ?? []) {
		if (!(LABEL_NOTE_IDS as readonly string[]).includes(note.id)) continue;
		const label = note.params?.label;
		if (typeof label !== 'string' || label === '') continue;
		const messages = byLabel.get(label) ?? [];
		if (note.message && !messages.includes(note.message)) {
			messages.push(note.message);
		}
		byLabel.set(label, messages);
	}
	return byLabel;
}
