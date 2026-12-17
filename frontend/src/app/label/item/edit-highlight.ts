/**
 * Which edit-highlight palette to use for `<- edited` lines (specs 035 and 049).
 * Whole alternative/exception flow create/remove uses flow-add / flow-remove; everything else uses step.
 */
export type EditHighlightMode = 'step' | 'flow-add' | 'flow-remove';

const WHOLE_FLOW_FIELDS = new Set(['alt_flow_steps_block', 'exc_flow_steps_block']);

/** Resolves highlight mode from the item's kind and field (display-only). */
export function editHighlightMode(kind: string, field: string): EditHighlightMode {
  if (!WHOLE_FLOW_FIELDS.has(field)) {
    return 'step';
  }
  if (kind === 'ADD') {
    return 'flow-add';
  }
  if (kind === 'DEL') {
    return 'flow-remove';
  }
  return 'step';
}

/** CSS class for an edited line on the origin (before/removed) column. */
export function originHighlightClass(mode: EditHighlightMode): string | null {
  switch (mode) {
    case 'flow-remove':
      return 'highlight-flow-remove';
    case 'flow-add':
      return null;
    default:
      return 'highlight-before';
  }
}

/** CSS class for an edited line on the target (after/added) column. */
export function targetHighlightClass(mode: EditHighlightMode): string | null {
  switch (mode) {
    case 'flow-add':
      return 'highlight-flow-add';
    case 'flow-remove':
      return null;
    default:
      return 'highlight-after';
  }
}
