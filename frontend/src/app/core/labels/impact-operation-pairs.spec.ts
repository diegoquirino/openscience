import {
  HIGH_OPERATIONS,
  isAllowedPair,
  isImpactAllowedForOperation,
  isOperationAllowedForImpact,
  LOW_OPERATIONS,
  operationPairBlockReason,
} from './impact-operation-pairs';
import { MAINTENANCE_OPERATIONS } from './response-labels';

describe('impact-operation-pairs', () => {
  it('allows the twelve pairs and refuses the four forbidden ones', () => {
    for (const operation of LOW_OPERATIONS) {
      expect(isAllowedPair('LOW', operation)).toBe(true);
    }
    for (const operation of HIGH_OPERATIONS) {
      expect(isAllowedPair('HIGH', operation)).toBe(true);
    }
    expect(isAllowedPair('HIGH', 'KEEP')).toBe(false);
    expect(isAllowedPair('LOW', 'REMOVE')).toBe(false);
    expect(isAllowedPair('LOW', 'CREATE')).toBe(false);
    expect(isAllowedPair('LOW', 'FLAG')).toBe(false);
  });

  it('disables only incompatible operations once impact is chosen', () => {
    expect(isOperationAllowedForImpact(null, 'KEEP')).toBe(true);
    expect(isOperationAllowedForImpact('LOW', 'KEEP')).toBe(true);
    expect(isOperationAllowedForImpact('LOW', 'FLAG')).toBe(false);
    expect(isOperationAllowedForImpact('HIGH', 'KEEP')).toBe(false);
    expect(isOperationAllowedForImpact('HIGH', 'FLAG')).toBe(true);
    expect(MAINTENANCE_OPERATIONS.filter((op) => !isOperationAllowedForImpact('LOW', op))).toEqual([
      'REMOVE',
      'CREATE',
      'FLAG',
    ]);
  });

  it('disables incompatible impact once operation is chosen', () => {
    expect(isImpactAllowedForOperation('HIGH', 'KEEP')).toBe(false);
    expect(isImpactAllowedForOperation('LOW', 'KEEP')).toBe(true);
    expect(isImpactAllowedForOperation('LOW', 'FLAG')).toBe(false);
    expect(isImpactAllowedForOperation('HIGH', null)).toBe(true);
  });

  it('explains why a blocked operation cannot be chosen', () => {
    expect(operationPairBlockReason('HIGH', 'KEEP')).toContain('high impact');
    expect(operationPairBlockReason('LOW', 'REMOVE')).toContain('low impact');
    expect(operationPairBlockReason('LOW', 'CREATE')).toContain('Create');
    expect(operationPairBlockReason('LOW', 'FLAG')).toContain('Flag');
    expect(operationPairBlockReason('LOW', 'KEEP')).toBe('');
  });
});
