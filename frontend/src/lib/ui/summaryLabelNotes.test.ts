import { describe, it, expect } from 'vitest';
import { getLabelNoteMessages } from './summaryLabelNotes';
import type { components } from '../../api-schema';

type Note = components['schemas']['Note'];

/** Build a note with sensible defaults, overriding only the tested fields. */
function note(overrides: Partial<Note> = {}): Note {
	return { id: 'notes.label_not_scored', params: {}, message: 'msg', ...overrides };
}

describe('getLabelNoteMessages', () => {
	it('returns an empty map for undefined or empty notes', () => {
		expect(getLabelNoteMessages(undefined).size).toBe(0);
		expect(getLabelNoteMessages(null).size).toBe(0);
		expect(getLabelNoteMessages([]).size).toBe(0);
	});

	it('ignores notes that are not label notes', () => {
		expect(getLabelNoteMessages([note({ id: 'notes.epi.no_origin' })]).size).toBe(0);
	});

	it('maps a label note to its label name and message', () => {
		const result = getLabelNoteMessages([
			note({ id: 'notes.label_not_scored', params: { label: 'Bio' }, message: 'Bio skipped' })
		]);
		expect([...result]).toEqual([['Bio', ['Bio skipped']]]);
	});

	it('keeps label_restricted notes as well', () => {
		const result = getLabelNoteMessages([
			note({
				id: 'notes.label_restricted',
				params: { label: 'Label Rouge' },
				message: 'restricted'
			})
		]);
		expect(result.get('Label Rouge')).toEqual(['restricted']);
	});

	it('skips notes without a label name', () => {
		expect(getLabelNoteMessages([note({ params: {} })]).size).toBe(0);
	});

	it('merges notes about the same label into one entry', () => {
		const result = getLabelNoteMessages([
			note({ id: 'notes.label_not_scored', params: { label: 'Bio' }, message: 'm1' }),
			note({ id: 'notes.label_restricted', params: { label: 'Bio' }, message: 'm2' })
		]);
		expect(result.get('Bio')).toEqual(['m1', 'm2']);
	});

	it('deduplicates identical messages for the same label', () => {
		const result = getLabelNoteMessages([
			note({ params: { label: 'Bio' }, message: 'same' }),
			note({ params: { label: 'Bio' }, message: 'same' })
		]);
		expect(result.get('Bio')).toEqual(['same']);
	});

	it('keeps distinct labels in first-seen order', () => {
		const result = getLabelNoteMessages([
			note({ params: { label: 'A' } }),
			note({ params: { label: 'B' } })
		]);
		expect([...result.keys()]).toEqual(['A', 'B']);
	});
});
