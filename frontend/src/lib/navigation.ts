export type Section = 'explore' | 'models' | 'comparisons';
/** Any unknown or empty hash opens the default section. */
export const sectionFromHash = (hash: string): Section => hash === '#modelos' ? 'models' : hash === '#comparaciones' ? 'comparisons' : 'explore';
