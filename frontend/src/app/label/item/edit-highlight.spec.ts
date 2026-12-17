import { editHighlightMode, originHighlightClass, targetHighlightClass } from './edit-highlight';

describe('editHighlightMode', () => {
  it('uses flow-add for entire alternative/exception flow additions', () => {
    expect(editHighlightMode('ADD', 'alt_flow_steps_block')).toBe('flow-add');
    expect(editHighlightMode('ADD', 'exc_flow_steps_block')).toBe('flow-add');
  });

  it('uses flow-remove for entire alternative/exception flow removals', () => {
    expect(editHighlightMode('DEL', 'alt_flow_steps_block')).toBe('flow-remove');
    expect(editHighlightMode('DEL', 'exc_flow_steps_block')).toBe('flow-remove');
  });

  it('uses step for other fields and for MOD of a whole-flow field', () => {
    expect(editHighlightMode('MOD', 'exc_flow_step')).toBe('step');
    expect(editHighlightMode('ADD', 'exc_flow_step')).toBe('step');
    expect(editHighlightMode('DEL', 'step')).toBe('step');
    expect(editHighlightMode('MOD', 'exc_flow_steps_block')).toBe('step');
    expect(editHighlightMode('ADD', 'steps_block')).toBe('step');
  });

  it('maps origin/target classes per mode', () => {
    expect(originHighlightClass('step')).toBe('highlight-before');
    expect(targetHighlightClass('step')).toBe('highlight-after');
    expect(originHighlightClass('flow-remove')).toBe('highlight-flow-remove');
    expect(targetHighlightClass('flow-remove')).toBeNull();
    expect(originHighlightClass('flow-add')).toBeNull();
    expect(targetHighlightClass('flow-add')).toBe('highlight-flow-add');
  });
});
