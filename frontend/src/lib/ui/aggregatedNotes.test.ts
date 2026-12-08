import { describe, it, expect } from 'vitest';
import { getAggregatedNotes, getNoCountryNoteMessage } from './aggregatedNotes';
import type { components } from '../../api-schema';

type Note = components['schemas']['Note'];

/** Build a note with sensible defaults, overriding only the tested fields. */
function note(overrides: Partial<Note> = {}): Note {
	return { id: 'notes.epi.no_origin', params: {}, message: 'msg', ...overrides };
}

describe('getAggregatedNotes', () => {
	it('returns nothing without notes', () => {
		expect(getAggregatedNotes(undefined, new Map())).toEqual([]);
		expect(getAggregatedNotes(null, new Map())).toEqual([]);
		expect(getAggregatedNotes({}, new Map())).toEqual([]);
	});

	it('ignores non-aggregated and distance.no_country notes', () => {
		const notes = {
			i1: [note({ id: 'notes.label_not_scored' }), note({ id: 'notes.distance.no_country' })]
		};
		expect(getAggregatedNotes(notes, new Map([['i1', 'Carrot']]))).toEqual([]);
	});

	it('groups ingredients by note type with the message', () => {
		const notes = {
			i1: [note({ id: 'notes.epi.no_origin', message: 'no origin' })],
			i2: [note({ id: 'notes.epi.no_origin', message: 'no origin' })]
		};
		const names = new Map([
			['i1', 'Carrot'],
			['i2', 'Onion']
		]);
		expect(getAggregatedNotes(notes, names)).toEqual([
			{ id: 'notes.epi.no_origin', message: 'no origin', ingredientNames: ['Carrot', 'Onion'] }
		]);
	});

	it('keeps one line per type', () => {
		const notes = {
			i1: [
				note({ id: 'notes.distance.not_found', message: 'dist' }),
				note({ id: 'notes.epi.no_origin', message: 'epi' })
			]
		};
		const result = getAggregatedNotes(notes, new Map([['i1', 'Carrot']]));
		expect(result.map((n) => n.id).sort()).toEqual([
			'notes.distance.not_found',
			'notes.epi.no_origin'
		]);
	});

	it('keeps one line per type and message', () => {
		const notes = {
			i1: [
				note({ id: 'notes.distance.not_found', message: 'dist1' }),
				note({ id: 'notes.epi.no_origin', message: 'epi' })
			],
			i2: [
				note({ id: 'notes.distance.not_found', message: 'dist2' }),
				note({ id: 'notes.epi.no_origin', message: 'epi' })
			]
		};
		const result = getAggregatedNotes(
			notes,
			new Map([
				['i1', 'Carrot'],
				['i2', 'Onion']
			])
		);
		expect(result.map((n) => n.id + '-' + n.message).sort()).toEqual([
			'notes.distance.not_found-dist1',
			'notes.distance.not_found-dist2',
			'notes.epi.no_origin-epi'
		]);
	});

	it('ignores ingredients missing from the name map', () => {
		const notes = { i1: [note({ id: 'notes.epi.no_origin' })] };
		expect(getAggregatedNotes(notes, new Map())).toEqual([]);
	});

	it('keeps the order of the name map iteration (editor order)', () => {
		const notes = {
			i2: [note({ id: 'notes.epi.no_origin', message: 'm' })],
			i1: [note({ id: 'notes.epi.no_origin', message: 'm' })]
		};
		const names = new Map([
			['i1', 'Carrot'],
			['i2', 'Onion']
		]);
		// Object.entries iterates by insertion order of the notes object (i2 then
		// i1); the display should follow that collection order, not the name map.
		expect(getAggregatedNotes(notes, names)[0].ingredientNames).toEqual(['Onion', 'Carrot']);
	});
});

describe('getNoCountryNoteMessage', () => {
	it('returns null without notes or without the no_country note', () => {
		expect(getNoCountryNoteMessage(undefined)).toBeNull();
		expect(getNoCountryNoteMessage(null)).toBeNull();
		expect(getNoCountryNoteMessage({})).toBeNull();
		expect(getNoCountryNoteMessage({ i1: [note({ id: 'notes.epi.no_origin' })] })).toBeNull();
	});

	it('returns a single message even when several ingredients carry it', () => {
		const notes = {
			i1: [note({ id: 'notes.distance.no_country', message: 'no country' })],
			i2: [note({ id: 'notes.distance.no_country', message: 'no country' })]
		};
		expect(getNoCountryNoteMessage(notes)).toBe('no country');
	});
});
