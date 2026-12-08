/**
 * @fileoverview Base64url helpers for compact, URL-safe binary encoding.
 *
 * Uses the platform `btoa`/`atob` (available in browsers and Node ≥ 16) instead
 * of a dependency. The standard base64 alphabet is mapped to the URL-safe one
 * (`+`→`-`, `/`→`_`) and padding is stripped, so the output can sit in a query
 * parameter without percent-encoding.
 */

/**
 * Encode bytes as an unpadded base64url string.
 *
 * @param bytes - Binary payload (e.g. deflate output).
 * @returns Base64url text using only `A-Z a-z 0-9 - _`.
 */
export function encodeBase64Url(bytes: Uint8Array): string {
	let binary = '';
	// Process in chunks to avoid a "too many arguments" error on large arrays.
	const chunkSize = 0x8000;
	for (let i = 0; i < bytes.length; i += chunkSize) {
		binary += String.fromCharCode(...bytes.subarray(i, i + chunkSize));
	}
	return btoa(binary).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

/**
 * Decode an unpadded base64url string back to bytes.
 *
 * @param text - Base64url text.
 * @returns The decoded bytes.
 * @throws {Error} When `text` is not valid base64url.
 */
export function decodeBase64Url(text: string): Uint8Array {
	if (!/^[A-Za-z0-9_-]*$/.test(text)) {
		throw new Error('Invalid base64url input');
	}
	// Restore the standard alphabet and padding before calling atob.
	const standard = text.replace(/-/g, '+').replace(/_/g, '/');
	const padded = standard + '='.repeat((4 - (standard.length % 4)) % 4);
	const binary = atob(padded);
	const bytes = new Uint8Array(binary.length);
	for (let i = 0; i < binary.length; i++) {
		bytes[i] = binary.charCodeAt(i);
	}
	return bytes;
}
