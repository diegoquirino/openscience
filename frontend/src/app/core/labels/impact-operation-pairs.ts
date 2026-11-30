import { ChangeImpact, MaintenanceOperation } from './response-labels';

/** Operations allowed when change impact is LOW (spec 045; mirrors ResponseCodes). */
export const LOW_OPERATIONS: readonly MaintenanceOperation[] = [
  'KEEP',
  'UPDATE',
  'MERGE',
  'SPLIT',
  'REASSIGN',
];

/** Operations allowed when change impact is HIGH (spec 045; mirrors ResponseCodes). */
export const HIGH_OPERATIONS: readonly MaintenanceOperation[] = [
  'UPDATE',
  'REMOVE',
  'CREATE',
  'MERGE',
  'SPLIT',
  'REASSIGN',
  'FLAG',
];

const LOW_SET = new Set<string>(LOW_OPERATIONS);
const HIGH_SET = new Set<string>(HIGH_OPERATIONS);

/** Whether the impact × operation pair is one of the twelve allowed combinations. */
export function isAllowedPair(
  impact: ChangeImpact | null | undefined,
  operation: MaintenanceOperation | null | undefined,
): boolean {
  if (!impact || !operation) {
    return false;
  }
  if (impact === 'LOW') {
    return LOW_SET.has(operation);
  }
  return HIGH_SET.has(operation);
}

/** Whether an operation may be chosen with the current impact (all ops if impact is unset). */
export function isOperationAllowedForImpact(
  impact: ChangeImpact | null | undefined,
  operation: MaintenanceOperation,
): boolean {
  if (!impact) {
    return true;
  }
  return isAllowedPair(impact, operation);
}

/** Whether an impact may be chosen with the current operation (both if operation is unset). */
export function isImpactAllowedForOperation(
  impact: ChangeImpact,
  operation: MaintenanceOperation | null | undefined,
): boolean {
  if (!operation) {
    return true;
  }
  return isAllowedPair(impact, operation);
}

/**
 * Short reason shown under a disabled operation radio for the current impact.
 * Empty when the option is allowed or impact is not chosen yet.
 */
export function operationPairBlockReason(
  impact: ChangeImpact | null | undefined,
  operation: MaintenanceOperation,
): string {
  if (!impact || isOperationAllowedForImpact(impact, operation)) {
    return '';
  }
  if (impact === 'HIGH' && operation === 'KEEP') {
    return $localize`:@@item.pair.highKeep:Not available with high impact: the behavior changed, so Retain alone does not fit.`;
  }
  if (impact === 'LOW' && operation === 'REMOVE') {
    return $localize`:@@item.pair.lowRemove:Not available with low impact: the behavior is intact, so Discard alone does not fit.`;
  }
  if (impact === 'LOW' && operation === 'CREATE') {
    return $localize`:@@item.pair.lowCreate:Not available with low impact: there is no new behavior, so Create alone does not fit.`;
  }
  if (impact === 'LOW' && operation === 'FLAG') {
    return $localize`:@@item.pair.lowFlag:Not available with low impact: Flag means maintenance uncertainty, which does not fit a decided low impact.`;
  }
  return $localize`:@@item.pair.genericOp:Not available with the chosen change impact.`;
}

/**
 * Short reason shown under a disabled impact radio for the current operation.
 * Empty when the option is allowed or operation is not chosen yet.
 */
export function impactPairBlockReason(
  impact: ChangeImpact,
  operation: MaintenanceOperation | null | undefined,
): string {
  if (!operation || isImpactAllowedForOperation(impact, operation)) {
    return '';
  }
  if (impact === 'HIGH' && operation === 'KEEP') {
    return $localize`:@@item.pair.impactHighKeep:Not available with Keep: Retain alone only fits when impact is low.`;
  }
  if (impact === 'LOW' && operation === 'REMOVE') {
    return $localize`:@@item.pair.impactLowRemove:Not available with Remove: Discard alone only fits when impact is high.`;
  }
  if (impact === 'LOW' && operation === 'CREATE') {
    return $localize`:@@item.pair.impactLowCreate:Not available with Create: Create alone only fits when impact is high.`;
  }
  if (impact === 'LOW' && operation === 'FLAG') {
    return $localize`:@@item.pair.impactLowFlag:Not available with Flag: Flag only fits when impact is high.`;
  }
  return $localize`:@@item.pair.genericImpact:Not available with the chosen maintenance operation.`;
}
