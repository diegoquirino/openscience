import { BreakpointObserver } from '@angular/cdk/layout';
import { signal } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { ActivatedRoute, convertToParamMap, provideRouter, Router } from '@angular/router';
import { HttpErrorResponse } from '@angular/common/http';
import { MatDialog } from '@angular/material/dialog';
import { of, throwError } from 'rxjs';
import { LanguageService } from '../../core/language.service';
import { ToastService } from '../../core/toast.service';
import { ItemBody, LabelService, TaskBody } from '../label.service';
import { LabelItemComponent, unsavedKey } from './item.component';
import { UseCaseDialogComponent } from './usecase-dialog.component';

function labelWithoutIcons(el: HTMLElement): string {
  const clone = el.cloneNode(true) as HTMLElement;
  clone.querySelectorAll('mat-icon').forEach((node) => node.remove());
  return clone.textContent?.replace(/\s+/g, ' ').trim() ?? '';
}

const task: TaskBody = {
  id: 41,
  blockNumber: 1,
  role: 1,
  status: 'reserved',
  size: 3,
  answeredCount: 0,
  reservationExpiresAt: new Date(Date.now() + 10 * 60_000).toISOString(),
  serverNow: new Date().toISOString(),
};

const item: ItemBody = {
  position: 2,
  itemId: 9002,
  system: 'minitest',
  uc: 'UC01',
  kind: 'MOD',
  field: 'step',
  originVersion: '1.1',
  targetVersion: '1.2',
  originUsecase: 'Line one\nLine two',
  targetUsecase: 'Changed',
  originTests: 'System: minitest\nTest Case ID: tc-1   <- edited\nSummary: login',
  targetTests: 'System: minitest\nTest Case ID: tc-1   <- edited\nSummary: login updated',
  origin: 'Old step',
  target: 'New step',
  draft: null,
  _links: { 'vd:save-response': { href: '/api/v1/tasks/41/responses/9002' } },
};

describe('LabelItemComponent', () => {
  const saveResponse = vi.fn();
  const nextPending = vi.fn();
  const cancel = vi.fn();
  const clearUnsaved = vi.fn();
  const takeUnsaved = vi.fn();
  const keepOnSwitch = vi.fn();

  function create(
    options: {
      draft?: ItemBody['draft'];
      unsaved?: Record<string, string>;
      reservationExpiresAt?: string;
      item?: Partial<ItemBody>;
    } = {},
  ) {
    const held = options.reservationExpiresAt ? { ...task, reservationExpiresAt: options.reservationExpiresAt } : task;
    takeUnsaved.mockReturnValue(options.unsaved);
    TestBed.configureTestingModule({
      providers: [
        provideRouter([]),
        {
          provide: ToastService,
          useValue: { error: vi.fn(), success: vi.fn(), warn: vi.fn(), info: vi.fn(), show: vi.fn(), action: vi.fn() },
        },
        {
          provide: LabelService,
          useValue: {
            task: signal(held),
            clockOffsetMs: signal(0),
            currentTask: () => of(held),
            getItem: () => of({ ...item, ...options.item, draft: options.draft ?? null }),
            saveResponse,
            nextPending,
            cancel,
          },
        },
        { provide: LanguageService, useValue: { takeUnsaved, clearUnsaved, keepOnSwitch, saveUnsaved: vi.fn(), peekUnsaved: vi.fn() } },
        { provide: ActivatedRoute, useValue: { paramMap: of(convertToParamMap({ position: '2' })) } },
      ],
    });
    const fixture = TestBed.createComponent(LabelItemComponent);
    fixture.detectChanges();
    return fixture;
  }

  beforeEach(() => vi.resetAllMocks());

  function columns(root: HTMLElement, panelTestId = 'panel-change') {
    const scope = root.querySelector(`[data-testid="${panelTestId}"]`) ?? root;
    return Array.from(scope.querySelectorAll<HTMLElement>('.column')).map((column) => ({
      side: column.dataset['side'],
      title: column.querySelector('.block-title')?.textContent?.trim() ?? null,
      lines: Array.from(column.querySelectorAll('.usecase-line')).map((line) => ({
        text: line.textContent?.trim() ?? '',
        edited: line.classList.contains('edited'),
        highlightBefore: line.classList.contains('highlight-before'),
        highlightAfter: line.classList.contains('highlight-after'),
        highlightFlowAdd: line.classList.contains('highlight-flow-add'),
        highlightFlowRemove: line.classList.contains('highlight-flow-remove'),
      })),
      missing: column.querySelector('.missing-usecase')?.textContent?.trim() ?? null,
    }));
  }

  it('shows the header and full use cases with distinct before/after edit colors', async () => {
    const fixture = create({
      item: {
        originUsecase: 'step 1 "old" <- edited\nstep 2',
        targetUsecase: 'step 1 "new" <- edited\nstep 2',
      },
    });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.querySelector('.location')?.textContent).toBe('Basic flow step · Modification');
    expect(root.querySelector('.system')?.textContent).toBe('minitest');
    expect(root.querySelector('.uc')?.textContent).toBe('UC01');
    expect(columns(root)).toEqual([
      {
        side: 'origin',
        title: 'Before',
        lines: [
          {
            text: 'step 1 "old"',
            edited: true,
            highlightBefore: true,
            highlightAfter: false,
            highlightFlowAdd: false,
            highlightFlowRemove: false,
          },
          {
            text: 'step 2',
            edited: false,
            highlightBefore: false,
            highlightAfter: false,
            highlightFlowAdd: false,
            highlightFlowRemove: false,
          },
        ],
        missing: null,
      },
      {
        side: 'target',
        title: 'After',
        lines: [
          {
            text: 'step 1 "new"',
            edited: true,
            highlightBefore: false,
            highlightAfter: true,
            highlightFlowAdd: false,
            highlightFlowRemove: false,
          },
          {
            text: 'step 2',
            edited: false,
            highlightBefore: false,
            highlightAfter: false,
            highlightFlowAdd: false,
            highlightFlowRemove: false,
          },
        ],
        missing: null,
      },
    ]);
    expect(root.querySelector('.no-difference')).toBeNull();
    const originKeywords = Array.from(
      root.querySelectorAll('.column[data-side=origin] .claret-keyword'),
    ).map((node) => node.textContent);
    const originStrings = Array.from(
      root.querySelectorAll('.column[data-side=origin] .claret-string'),
    ).map((node) => node.textContent);
    expect(originKeywords).toContain('step');
    expect(originStrings).toContain('"old"');
  });

  it('shows full use cases for ADD and DEL on both columns', async () => {
    const add = create({
      item: {
        kind: 'ADD',
        origin: '',
        target: 'new',
        originUsecase: '(the use case does not exist in this version)',
        targetUsecase: 'exception 3 "New" <- edited',
      },
    });
    await add.whenStable();
    expect(columns(add.nativeElement)).toEqual([
      {
        side: 'origin',
        title: 'Before',
        lines: [],
        missing: '(this use case does not exist in this version)',
      },
      {
        side: 'target',
        title: 'Added text',
        lines: [
          {
            text: 'exception 3 "New"',
            edited: true,
            highlightBefore: false,
            highlightAfter: true,
            highlightFlowAdd: false,
            highlightFlowRemove: false,
          },
        ],
        missing: null,
      },
    ]);

    TestBed.resetTestingModule();
    const del = create({
      item: {
        kind: 'DEL',
        origin: 'old',
        target: '',
        originUsecase: 'exception 5 "Old" <- edited',
        targetUsecase: '(the use case does not exist in this version)',
      },
    });
    await del.whenStable();
    expect(columns(del.nativeElement)).toEqual([
      {
        side: 'origin',
        title: 'Removed text',
        lines: [
          {
            text: 'exception 5 "Old"',
            edited: true,
            highlightBefore: true,
            highlightAfter: false,
            highlightFlowAdd: false,
            highlightFlowRemove: false,
          },
        ],
        missing: null,
      },
      {
        side: 'target',
        title: 'After',
        lines: [],
        missing: '(this use case does not exist in this version)',
      },
    ]);
  });

  it('uses light-green / light-red classes for entire alternative or exception flow create/remove', async () => {
    const add = create({
      item: {
        kind: 'ADD',
        field: 'exc_flow_steps_block',
        origin: '',
        target: 'exception 3 "New"',
        originUsecase: 'usecase "X" {\n}',
        targetUsecase: 'exception 3 "New" <- edited\n  step 1 system "alerts" <- edited',
      },
    });
    await add.whenStable();
    const addTarget = columns(add.nativeElement)[1].lines;
    expect(addTarget.every((line) => line.highlightFlowAdd && !line.highlightAfter)).toBe(true);

    TestBed.resetTestingModule();
    const del = create({
      item: {
        kind: 'DEL',
        field: 'alt_flow_steps_block',
        origin: 'alternative 1 "Old"',
        target: '',
        originUsecase: 'alternative 1 "Old" <- edited\n  step 1 "gone" <- edited',
        targetUsecase: 'usecase "X" {\n}',
      },
    });
    await del.whenStable();
    const delOrigin = columns(del.nativeElement)[0].lines;
    expect(delOrigin.every((line) => line.highlightFlowRemove && !line.highlightBefore)).toBe(true);
  });

  it('shows META headings with the full use cases of each version', async () => {
    const fixture = create({
      item: {
        kind: 'META',
        field: 'requirements',
        origin: '',
        target: 'REQ-07',
        originUsecase: 'uc before',
        targetUsecase: 'uc after',
      },
    });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.querySelector('.location')?.textContent).toBe('Requirements link · Metadata');
    expect(columns(root).map((column) => column.title)).toEqual([
      'Requirements link: before',
      'Requirements link: after',
    ]);
    expect(columns(root)[0].lines[0]?.text).toBe('uc before');
    expect(columns(root)[1].lines[0]?.text).toBe('uc after');
  });

  it('warns when both full use cases are identical, and shows an unknown field as is', async () => {
    const fixture = create({
      item: {
        kind: 'META',
        field: 'custom_field',
        originUsecase: 'same',
        targetUsecase: 'same',
      },
    });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.querySelector('.no-difference')?.textContent?.trim()).toBe('No text difference in this part');
    expect(root.querySelector('.location')?.textContent).toBe('custom_field · Metadata');
  });

  it('keeps Continue disabled until both questions are answered', async () => {
    const fixture = create();
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.textContent).toContain('2 of 3');
    expect(root.querySelector('.counter')?.textContent?.trim()).toBe('2 of 3');
    const button = root.querySelector('button[type=submit]') as HTMLButtonElement;
    expect(button.disabled).toBe(true);

    fixture.componentInstance['setImpact']('HIGH');
    fixture.detectChanges();
    expect(button.disabled).toBe(true);

    fixture.componentInstance['setOperation']('UPDATE');
    fixture.detectChanges();
    expect(button.disabled).toBe(false);
  });

  it('opens the full use case of each version in a dialog and leaves the choices untouched (T015)', async () => {
    const fixture = create({
      draft: { changeImpact: 'LOW', maintenanceOperation: 'KEEP', comment: 'mine', language: 'pt-BR' },
    });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;
    const dialog = TestBed.inject(MatDialog);
    const open = vi.spyOn(dialog, 'open').mockReturnValue(undefined as never);
    vi.spyOn(TestBed.inject(BreakpointObserver), 'isMatched').mockReturnValue(false);

    const buttons = Array.from(root.querySelectorAll<HTMLButtonElement>('button.open-usecase'));
    expect(buttons.map((button) => labelWithoutIcons(button))).toEqual([
      'Enlarge use case (1.1)',
      'Enlarge use case (1.2)',
    ]);

    buttons[0].click();
    buttons[1].click();

    const [previous, modified] = open.mock.calls;
    expect(previous[0]).toBe(UseCaseDialogComponent);
    expect(previous[1]).toMatchObject({
      width: '960px',
      restoreFocus: buttons[0],
      data: {
        side: 'origin',
        uc: 'UC01',
        version: '1.1',
        text: 'Line one\nLine two',
        position: 2,
        size: 3,
        kind: 'usecase',
      },
    });
    expect(modified[1]).toMatchObject({
      restoreFocus: buttons[1],
      data: { side: 'target', version: '1.2', text: 'Changed', kind: 'usecase' },
    });
    expect(fixture.componentInstance['impact']()).toBe('LOW');
    expect(fixture.componentInstance['operation']()).toBe('KEEP');
    expect(fixture.componentInstance['comment']()).toBe('mine');
  });

  it('opens the full test suite of each version in a dialog and leaves the choices untouched', async () => {
    const fixture = create({
      draft: { changeImpact: 'LOW', maintenanceOperation: 'KEEP', comment: 'mine', language: 'pt-BR' },
    });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;
    const open = vi.spyOn(TestBed.inject(MatDialog), 'open').mockReturnValue(undefined as never);
    vi.spyOn(TestBed.inject(BreakpointObserver), 'isMatched').mockReturnValue(false);

    const buttons = Array.from(root.querySelectorAll<HTMLButtonElement>('button.open-suite'));
    expect(buttons.map((button) => labelWithoutIcons(button))).toEqual([
      'Enlarge test suite (1.1)',
      'Enlarge test suite (1.2)',
    ]);

    buttons[0].click();
    buttons[1].click();

    const [previous, modified] = open.mock.calls;
    expect(previous[0]).toBe(UseCaseDialogComponent);
    expect(previous[1]).toMatchObject({
      width: '960px',
      restoreFocus: buttons[0],
      data: {
        side: 'origin',
        uc: 'UC01',
        version: '1.1',
        text: item.originTests,
        kind: 'suite',
        position: 2,
        size: 3,
      },
    });
    expect(modified[1]).toMatchObject({
      restoreFocus: buttons[1],
      data: { side: 'target', version: '1.2', text: item.targetTests, kind: 'suite' },
    });
    expect(fixture.componentInstance['impact']()).toBe('LOW');
    expect(fixture.componentInstance['operation']()).toBe('KEEP');
    expect(fixture.componentInstance['comment']()).toBe('mine');
  });

  it('opens the dialog full screen on a narrow screen for enlarge', async () => {
    const fixture = create({ item: { kind: 'ADD', origin: '', target: 'new flow' } });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;
    const open = vi.spyOn(TestBed.inject(MatDialog), 'open').mockReturnValue(undefined as never);
    vi.spyOn(TestBed.inject(BreakpointObserver), 'isMatched').mockReturnValue(true);

    const first = root.querySelector<HTMLButtonElement>('.column[data-side=origin] button.open-usecase');
    expect(first).not.toBeNull();
    expect(root.querySelector('.column[data-side=origin] .block')).not.toBeNull();
    first?.click();

    expect(open.mock.calls[0][1]).toMatchObject({ width: '100vw', height: '100dvh', panelClass: 'usecase-dialog-full' });

    const suite = root.querySelector<HTMLButtonElement>('[data-testid="panel-tests"] .column[data-side=origin] button.open-suite');
    suite?.click();
    expect(open.mock.calls[1][1]).toMatchObject({
      width: '100vw',
      height: '100dvh',
      panelClass: 'usecase-dialog-full',
      data: { kind: 'suite' },
    });
  });

  it('shows both statements with the explanation of every option and the precedence rule (T018)', async () => {
    const fixture = create();
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.querySelector('.impact legend')?.textContent?.replace(/\s+/g, ' ').trim()).toBe(
      'Does this edit change the behavior that the use case specifies? *',
    );
    expect(root.querySelector('.operation legend')?.textContent?.replace(/\s+/g, ' ').trim()).toBe(
      'What should be done with the manual test cases that exercise this part? *',
    );
    expect(root.querySelectorAll('.impact .required, .operation .required')).toHaveLength(2);
    expect(root.querySelectorAll('.impact input[type=radio]')).toHaveLength(2);
    expect(root.querySelectorAll('.operation input[type=radio]')).toHaveLength(8);

    const explanation = (id: string) => root.querySelector(`#${id}`)?.textContent;
    expect(explanation('impact-LOW')).toContain('does not change the observable behavior');
    expect(explanation('impact-HIGH')).toContain('so vague that the tester cannot decide');
    expect(explanation('operation-FLAG')).toContain('human analysis is needed');

    // The accessible name of a radio stays its short label; the explanation is its description.
    const high = root.querySelector<HTMLInputElement>('.impact input[type=radio][value=HIGH]');
    expect(high?.getAttribute('aria-describedby')).toBe('impact-HIGH');
    expect(root.querySelector('.operation label[for$="-input"]')).not.toBeNull();
    expect(Array.from(root.querySelectorAll('.operation mat-radio-button label')).map((l) => l.textContent?.trim())).toEqual([
      'Keep',
      'Update',
      'Remove',
      'Create',
      'Merge',
      'Split',
      'Reassign',
      'Flag',
    ]);
    expect(root.querySelectorAll('.impact .option-label')).toHaveLength(2);
    expect(root.querySelectorAll('.operation .option-label')).toHaveLength(8);
    expect(root.querySelector('[data-testid="impact-tag-LOW"]')?.className).toContain('impact-LOW');
    expect(root.querySelector('[data-testid="impact-tag-HIGH"]')?.className).toContain('impact-HIGH');
    expect(root.querySelector('[data-testid="impact-tag-LOW"]')?.className).toContain('impact-size');
    expect(root.querySelector('[data-testid="operation-tag-KEEP"]')?.className).toContain('operation-KEEP');
    expect(root.querySelector('[data-testid="operation-tag-FLAG"]')?.className).toContain('operation-FLAG');
    expect(root.querySelector('.explanation.option-label')).toBeNull();
    expect(root.querySelectorAll('.explanation .option-label')).toHaveLength(0);

    expect(root.querySelector('.precedence .intro')?.textContent).toBe(
      'If more than one applies, choose the one with the greatest consequence:',
    );
    expect(root.querySelector('.precedence .order')?.textContent).toBe(
      'Flag > Remove > Merge > Split > Create > Update > Reassign > Keep',
    );

    const afterNote = root.querySelector('[data-testid="panel-operation"] .after-note');
    expect(afterNote?.getAttribute('role')).toBe('note');
    expect(afterNote?.textContent?.replace(/\s+/g, ' ').trim()).toContain('regenerate-all');
    expect(afterNote?.textContent?.replace(/\s+/g, ' ').trim()).toContain('substitute for that After view');
    expect(root.querySelector('[data-testid="panel-change"] .columns[appsyncscroll]')).not.toBeNull();
    expect(root.querySelector('[data-testid="panel-tests"] .columns[appsyncscroll]')).not.toBeNull();
  });

  it('disables incompatible operations for the chosen impact and clears an invalid pair', async () => {
    const fixture = create();
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;
    const host = fixture.componentInstance;

    host['setImpact']('LOW');
    fixture.detectChanges();
    const disabledOps = Array.from(
      root.querySelectorAll<HTMLInputElement>('.operation input[type=radio]:disabled'),
    ).map((input) => input.value);
    expect(disabledOps.sort()).toEqual(['CREATE', 'FLAG', 'REMOVE']);
    expect(root.querySelector('#operation-FLAG .pair-block')?.textContent).toContain('low impact');
    expect(root.querySelector('#operation-KEEP .pair-block')).toBeNull();

    host['setOperation']('KEEP');
    fixture.detectChanges();
    expect(host['canContinue']()).toBe(true);

    host['setImpact']('HIGH');
    fixture.detectChanges();
    expect(host['operation']()).toBeNull();
    expect(host['canContinue']()).toBe(false);
    expect(root.querySelector('.operation input[type=radio][value=KEEP]')?.hasAttribute('disabled')).toBe(true);
    expect(root.querySelector('#operation-KEEP .pair-block')?.textContent).toContain('high impact');

    host['setOperation']('UPDATE');
    fixture.detectChanges();
    expect(host['canContinue']()).toBe(true);
  });

  it('restores unsaved choices over the stored draft', async () => {    const fixture = create({
      draft: { changeImpact: 'LOW', maintenanceOperation: 'KEEP', comment: 'saved', language: 'pt-BR' },
      unsaved: { impact: 'HIGH', operation: 'FLAG', comment: 'typed' },
    });
    await fixture.whenStable();

    expect(takeUnsaved).toHaveBeenCalledWith(unsavedKey(41, 2));
    expect(fixture.componentInstance['impact']()).toBe('HIGH');
    expect(fixture.componentInstance['operation']()).toBe('FLAG');
    expect(fixture.componentInstance['comment']()).toBe('typed');
    expect(keepOnSwitch).toHaveBeenCalledWith(unsavedKey(41, 2), expect.any(Function));
  });

  it('saves the draft and moves to the next pending item', async () => {
    saveResponse.mockReturnValue(of({ ...task, answeredCount: 1 }));
    nextPending.mockReturnValue(of(3));
    const fixture = create({
      draft: { changeImpact: 'LOW', maintenanceOperation: 'KEEP', comment: null, language: 'pt-BR' },
    });
    await fixture.whenStable();
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);

    fixture.componentInstance['submit']();

    expect(saveResponse).toHaveBeenCalledWith('/api/v1/tasks/41/responses/9002', {
      changeImpact: 'LOW',
      maintenanceOperation: 'KEEP',
      comment: null,
    });
    expect(clearUnsaved).toHaveBeenCalledWith(unsavedKey(41, 2));
    expect(navigate).toHaveBeenCalledWith(['/label/items', 3]);
  });

  it('shows no expiry warning while time is left', async () => {
    const fixture = create();
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.querySelector('[role=timer]')?.textContent).toContain('0');
    expect(root.querySelector('[role=timer].expired')).toBeNull();
    expect(root.querySelector('p.warning')).toBeNull();
  });

  it('warns when the countdown is at zero and keeps the unsaved choices (T026)', async () => {
    const fixture = create({
      reservationExpiresAt: new Date(Date.now() - 5_000).toISOString(),
      unsaved: { impact: 'HIGH', operation: 'FLAG', comment: 'typed' },
    });
    await fixture.whenStable();
    fixture.detectChanges();
    const root = fixture.nativeElement as HTMLElement;

    expect(root.querySelector('[role=timer]')?.textContent).toContain('00:00');
    expect(root.querySelector('[role=timer].expired')).not.toBeNull();
    expect(root.querySelector('p.warning[role=alert]')).not.toBeNull();
    expect(fixture.componentInstance['impact']()).toBe('HIGH');
    expect(fixture.componentInstance['operation']()).toBe('FLAG');
    expect(fixture.componentInstance['comment']()).toBe('typed');
    const button = root.querySelector('button[type=submit]') as HTMLButtonElement;
    expect(button.disabled).toBe(false);
  });

  it('offers a new block when the save finds the block gone (T026)', async () => {
    saveResponse.mockReturnValue(throwError(() => new HttpErrorResponse({ status: 404 })));
    const fixture = create({
      draft: { changeImpact: 'LOW', maintenanceOperation: 'KEEP', comment: null, language: 'pt-BR' },
    });
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;
    expect(root.querySelector('a.new-block')).toBeNull();

    fixture.componentInstance['submit']();
    fixture.detectChanges();

    const toast = TestBed.inject(ToastService) as unknown as { error: ReturnType<typeof vi.fn> };
    expect(toast.error).toHaveBeenCalled();
    expect(root.querySelector('a.new-block')?.getAttribute('href')).toBe('/label');
    expect(clearUnsaved).not.toHaveBeenCalled();
  });

  it('saves a complete answer when leaving the item (spec 061)', async () => {
    saveResponse.mockReturnValue(of({ ...task, answeredCount: 1 }));
    const fixture = create({
      draft: { changeImpact: 'LOW', maintenanceOperation: 'KEEP', comment: null, language: 'pt-BR' },
    });
    await fixture.whenStable();

    let allowed: boolean | undefined;
    fixture.componentInstance.persistBeforeLeave().subscribe((value) => {
      allowed = value;
    });

    expect(saveResponse).toHaveBeenCalledWith('/api/v1/tasks/41/responses/9002', {
      changeImpact: 'LOW',
      maintenanceOperation: 'KEEP',
      comment: null,
    });
    expect(allowed).toBe(true);
  });

  it('goes to the review when no item is pending', async () => {
    saveResponse.mockReturnValue(of({ ...task, answeredCount: 3 }));
    nextPending.mockReturnValue(of(null));
    const fixture = create({
      draft: { changeImpact: 'HIGH', maintenanceOperation: 'MERGE', comment: 'x', language: 'en-US' },
    });
    await fixture.whenStable();
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);

    fixture.componentInstance['submit']();

    expect(navigate).toHaveBeenCalledWith(['/label/review']);
  });

  it('renders five expandable panels with Test suite collapsed by default and floating actions', async () => {
    const fixture = create();
    await fixture.whenStable();
    const root = fixture.nativeElement as HTMLElement;
    const panels = root.querySelectorAll('mat-expansion-panel');
    expect(panels.length).toBe(5);
    expect(root.querySelector('[data-testid="panel-change"]')).not.toBeNull();
    const actions = root.querySelector('[data-testid="panel-actions"]');
    expect(actions).not.toBeNull();
    expect(actions?.classList.contains('actions-float')).toBe(true);
    expect(actions?.querySelector('button[type=submit]')).not.toBeNull();
    const suite = root.querySelector('[data-testid="panel-tests"]');
    expect(suite).not.toBeNull();
    expect(suite?.classList.contains('mat-expanded')).toBe(false);
    const subtitle = suite?.querySelector('mat-panel-description')?.textContent?.replace(/\s+/g, ' ').trim();
    expect(subtitle).toContain('regenerate-all');
    expect(subtitle).toContain('rebuild everything from scratch');
  });

  it('cancels the block after confirmation and goes to the done screen', async () => {
    cancel.mockReturnValue(of(undefined));
    const confirmSpy = vi.spyOn(globalThis, 'confirm').mockReturnValue(true);
    const fixture = create();
    await fixture.whenStable();
    const navigate = vi.spyOn(TestBed.inject(Router), 'navigate').mockResolvedValue(true);
    const toast = TestBed.inject(ToastService) as unknown as { success: ReturnType<typeof vi.fn> };

    fixture.componentInstance['cancelBlock']();

    expect(confirmSpy).toHaveBeenCalled();
    expect(cancel).toHaveBeenCalledWith(expect.objectContaining({ id: 41 }));
    expect(navigate).toHaveBeenCalledWith(['/label/done'], { queryParams: { outcome: 'cancelled' } });
    expect(toast.success).toHaveBeenCalled();
    confirmSpy.mockRestore();
  });

  it('does not cancel when the confirmation is dismissed', async () => {
    const confirmSpy = vi.spyOn(globalThis, 'confirm').mockReturnValue(false);
    const fixture = create();
    await fixture.whenStable();

    fixture.componentInstance['cancelBlock']();

    expect(cancel).not.toHaveBeenCalled();
    confirmSpy.mockRestore();
  });
});
