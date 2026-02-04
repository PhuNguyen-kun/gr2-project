/**
 * Utility functions for word counting
 */

/**
 * Count words in a text string
 * @param text Input text
 * @returns Number of words
 */
export function countWords(text: string): number {
  if (!text || !text.trim()) return 0;
  return text
    .trim()
    .split(/\s+/)
    .filter((word) => word.length > 0).length;
}

/**
 * Count characters in a text string (excluding spaces)
 * @param text Input text
 * @returns Number of characters
 */
export function countCharacters(text: string): number {
  if (!text) return 0;
  return text.replace(/\s/g, '').length;
}
