import { ChangeImpact, MaintenanceOperation } from './response-labels';

/** CSS class for a change-impact code tag (spec 055). Add `impact-size` on the item screen. */
export function impactTagClass(code: ChangeImpact | string): string {
  return `label-code-tag impact-${code}`;
}

/** CSS class for a maintenance-operation code tag (spec 055). */
export function operationTagClass(code: MaintenanceOperation | string): string {
  return `label-code-tag operation-${code}`;
}
