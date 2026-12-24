import { BreakpointObserver } from '@angular/cdk/layout';
import { Component, DestroyRef, Injector, computed, inject, runInInjectionContext, signal } from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { HttpErrorResponse } from '@angular/common/http';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatDialog, MatDialogConfig } from '@angular/material/dialog';
import { MatExpansionModule } from '@angular/material/expansion';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatRadioModule } from '@angular/material/radio';
import { Observable, Subscription, catchError, map, of, switchMap, tap } from 'rxjs';
import { LanguageService } from '../../core/language.service';
import {
  CHANGE_IMPACTS,
  ChangeImpact,
  MAINTENANCE_OPERATIONS,
  MaintenanceOperation,
  changeImpactLabel,
  isChangeImpact,
  isMaintenanceOperation,
  maintenanceOperationLabel,
} from '../../core/labels/response-labels';
import { Links } from '../../core/hal';
import { problemMessage, problemOf, problemSlug, unexpectedErrorMessage } from '../../core/problem-messages';
import { ToastService } from '../../core/toast.service';
import { ItemBody, LabelService, NoActiveTaskError } from '../label.service';
import { missingTestsLabel, missingUsecaseLabel } from '../../core/labels/item-labels';
import {
  impactPairBlockReason,
  isAllowedPair,
  isImpactAllowedForOperation,
  isOperationAllowedForImpact,
  operationPairBlockReason,
} from '../../core/labels/impact-operation-pairs';
import { impactTagClass, operationTagClass } from '../../core/labels/label-code-tag';
import {
  OPERATION_PRECEDENCE,
  impactExplanation,
  impactStatement,
  operationExplanation,
  operationStatement,
  precedenceIntro,
} from '../../core/labels/question-texts';
import { unsavedKey } from '../unsaved-key';
import { ItemClock } from './item-clock';
import { ItemProgressComponent } from './item-progress.component';
import { editHighlightMode } from './edit-highlight';
import { buildItemLayout, buildSuiteLayout } from './item-layout';
import { SyncScrollDirective } from './sync-scroll.directive';
import { UseCaseDialogComponent, UseCaseDialogData } from './usecase-dialog.component';

export const COMMENT_MAX_LENGTH = 1000;

/** Below this width the use case dialog takes the whole screen (contracts/web.md). */
export const NARROW_QUERY = '(max-width: 599.98px)';

const WIDE_DIALOG: MatDialogConfig = {
  width: '960px',
  maxWidth: 'calc(100vw - 32px)',
  height: '85vh',
};

const FULL_SCREEN_DIALOG: MatDialogConfig = {
  width: '100vw',
  maxWidth: '100vw',
  height: '100dvh',
  maxHeight: '100dvh',
  panelClass: 'usecase-dialog-full',
};

export { unsavedKey };

/** Rich item screen of spec 008 (the simple screen of spec 007 stored the same codes and fields). */
@Component({
  selector: 'app-label-item',
  imports: [
    MatButtonModule,
    MatExpansionModule,
    MatFormFieldModule,
    MatIconModule,
    MatInputModule,
    MatProgressSpinnerModule,
    MatRadioModule,
    RouterLink,
    ItemProgressComponent,
    SyncScrollDirective,
  ],
  providers: [ItemClock],
  templateUrl: './item.component.html',
  styleUrl: './item.component.scss',
})
export class LabelItemComponent {
  private readonly route = inject(ActivatedRoute);
  private readonly router = inject(Router);
  private readonly labels = inject(LabelService);
  private readonly toast = inject(ToastService);
  private readonly language = inject(LanguageService);
  private readonly injector = inject(Injector);
  private readonly dialog = inject(MatDialog);
  private readonly breakpoints = inject(BreakpointObserver);
  private loading: Subscription | undefined;
  private skipPersistOnLeave = false;
  private persistedOnLeave = false;

  protected readonly commentMax = COMMENT_MAX_LENGTH;
  protected readonly impacts = CHANGE_IMPACTS;
  protected readonly operations = MAINTENANCE_OPERATIONS;
  protected readonly impactLabel = changeImpactLabel;
  protected readonly operationLabel = maintenanceOperationLabel;
  protected readonly impactTagClass = impactTagClass;
  protected readonly operationTagClass = operationTagClass;
  protected readonly impactExplanation = impactExplanation;
  protected readonly operationExplanation = operationExplanation;
  protected readonly impactText = impactStatement();
  protected readonly operationText = operationStatement();
  protected readonly precedenceText = precedenceIntro();
  protected readonly precedenceOrder = OPERATION_PRECEDENCE.map((code) => maintenanceOperationLabel(code)).join(' > ');

  protected readonly busy = signal(true);
  protected readonly saving = signal(false);
  protected readonly cancelling = signal(false);
  protected readonly blockLost = signal(false);
  protected readonly item = signal<ItemBody | null>(null);
  protected readonly impact = signal<ChangeImpact | null>(null);
  protected readonly operation = signal<MaintenanceOperation | null>(null);
  protected readonly comment = signal('');
  protected readonly task = this.labels.task;
  protected readonly position = computed(() => this.item()?.position ?? 0);
  protected readonly size = computed(() => this.task()?.size ?? 0);
  protected readonly clock = inject(ItemClock);
  protected readonly layout = computed(() => {
    const current = this.item();
    return current ? buildItemLayout(current) : null;
  });
  protected readonly suiteLayout = computed(() => {
    const current = this.item();
    return current ? buildSuiteLayout(current) : null;
  });
  /** Spec 049: step vs whole alt/exc flow create/remove highlight palette. */
  protected readonly highlightMode = computed(() => {
    const current = this.item();
    return current ? editHighlightMode(current.kind, current.field) : 'step';
  });
  protected readonly missingText = missingUsecaseLabel();
  protected readonly missingTestsText = missingTestsLabel();
  protected readonly canContinue = computed(
    () =>
      this.item() !== null &&
      isAllowedPair(this.impact(), this.operation()) &&
      this.comment().length <= COMMENT_MAX_LENGTH &&
      !this.saving(),
  );

  constructor() {
    inject(DestroyRef).onDestroy(() => {
      this.loading?.unsubscribe();
      this.stashUnsavedIfNeeded();
    });
    this.route.paramMap
      .pipe(
        map((params) => Number(params.get('position'))),
        takeUntilDestroyed(),
      )
      .subscribe((position) => this.leaveThenLoad(position));
  }

  /** Saves a complete answer of the item on screen before another item is shown (spec 061). */
  private leaveThenLoad(position: number): void {
    const current = this.item();
    if (current && current.position !== position && Number.isInteger(position) && position >= 1) {
      this.persistBeforeLeave().subscribe((ok) => {
        if (ok) {
          this.load(position);
        }
      });
      return;
    }
    this.load(position);
  }

  protected load(position: number): void {
    this.loading?.unsubscribe();
    this.busy.set(true);
        this.item.set(null);
    if (!Number.isInteger(position) || position < 1) {
      void this.router.navigate(['/label'], { replaceUrl: true });
      return;
    }
    this.loading = this.labels
      .currentTask()
      .pipe(switchMap((task) => this.labels.getItem(task.id, position)))
      .subscribe({
        next: (item) => {
          this.show(item);
          this.busy.set(false);
        },
        error: (error: unknown) => {
          this.busy.set(false);
          if (error instanceof NoActiveTaskError || (error instanceof HttpErrorResponse && error.status === 404)) {
            void this.router.navigate(['/label'], { replaceUrl: true });
            return;
          }
          this.toast.error(this.messageOf(error));
        },
      });
  }

  protected setImpact(value: unknown): void {
    const impact = isChangeImpact(value) ? value : null;
    this.impact.set(impact);
    const operation = this.operation();
    if (operation && impact && !isAllowedPair(impact, operation)) {
      this.operation.set(null);
    }
  }

  protected setOperation(value: unknown): void {
    const operation = isMaintenanceOperation(value) ? value : null;
    this.operation.set(operation);
    const impact = this.impact();
    if (impact && operation && !isAllowedPair(impact, operation)) {
      this.impact.set(null);
    }
  }

  protected operationEnabled(code: MaintenanceOperation): boolean {
    return isOperationAllowedForImpact(this.impact(), code);
  }

  protected impactEnabled(code: ChangeImpact): boolean {
    return isImpactAllowedForOperation(code, this.operation());
  }

  protected operationBlockReason(code: MaintenanceOperation): string {
    return operationPairBlockReason(this.impact(), code);
  }

  protected impactBlockReason(code: ChangeImpact): string {
    return impactPairBlockReason(code, this.operation());
  }

  protected onComment(event: Event): void {
    this.comment.set((event.target as HTMLTextAreaElement).value);
  }

  /** Opens the full use case of one version in a modal; the choices of the item are not touched. */
  protected openUsecase(side: 'origin' | 'target', event: Event): void {
    this.openMarkedText(side, event, 'usecase');
  }

  /** Opens the full test suite of one version in a modal (spec 041); choices stay untouched. */
  protected openSuite(side: 'origin' | 'target', event: Event): void {
    this.openMarkedText(side, event, 'suite');
  }

  private openMarkedText(side: 'origin' | 'target', event: Event, kind: 'usecase' | 'suite'): void {
    const current = this.item();
    if (!current) {
      return;
    }
    const origin = side === 'origin';
    const data: UseCaseDialogData = {
      side,
      uc: current.uc,
      version: (origin ? current.originVersion : current.targetVersion) ?? '-',
      text:
        kind === 'suite'
          ? origin
            ? current.originTests
            : current.targetTests
          : origin
            ? current.originUsecase
            : current.targetUsecase,
      position: current.position,
      size: this.size(),
      clock: this.clock,
      kind,
      highlightMode: editHighlightMode(current.kind, current.field),
    };
    const size = this.breakpoints.isMatched(NARROW_QUERY) ? FULL_SCREEN_DIALOG : WIDE_DIALOG;
    this.dialog.open(UseCaseDialogComponent, {
      ...size,
      data,
      autoFocus: 'first-tabbable',
      restoreFocus: event.currentTarget instanceof HTMLElement ? event.currentTarget : true,
    });
  }

  protected previousPosition(): number | null {
    return this.position() > 1 ? this.position() - 1 : null;
  }

  protected retry(): void {
    this.load(this.position() || Number(this.route.snapshot.paramMap.get('position')));
  }

  /** Abandon the held block after confirmation; drafts of this task are discarded (spec 023). */
  protected cancelBlock(): void {
    const task = this.task();
    if (!task || this.cancelling() || this.saving()) {
      return;
    }
    const confirmed = globalThis.confirm(
      $localize`:@@label.item.cancelConfirm:Cancel this block? All answers in this block will be discarded and the block will return to the queue.`,
    );
    if (!confirmed) {
      return;
    }
    this.cancelling.set(true);
    this.skipPersistOnLeave = true;
    this.labels.cancel(task).subscribe({
      next: () => {
        this.cancelling.set(false);
        this.toast.success(
          $localize`:@@label.item.cancelSuccess:Block cancelled. Your answers for this block were discarded.`,
        );
        void this.router.navigate(['/label/done'], { queryParams: { outcome: 'cancelled' } });
      },
      error: (error: unknown) => {
        this.cancelling.set(false);
        this.skipPersistOnLeave = false;
        this.toast.error(this.messageOf(error));
      },
    });
  }

  protected submit(): void {
    const item = this.item();
    const impact = this.impact();
    const operation = this.operation();
    if (!item || !impact || !operation || !this.canContinue()) {
      return;
    }
    const href = Links.of(item).href('save-response');
    if (!href) {
      this.toast.error(unexpectedErrorMessage());
      return;
    }
    this.saving.set(true);
        this.blockLost.set(false);
    const position = item.position;
    this.labels
      .saveResponse(href, {
        changeImpact: impact,
        maintenanceOperation: operation,
        comment: this.comment().length > 0 ? this.comment() : null,
      })
      .pipe(
        switchMap((task) => {
          this.language.clearUnsaved(unsavedKey(task.id, position));
          return this.labels.nextPending(task, position);
        }),
      )
      .subscribe({
        next: (next) => {
          this.saving.set(false);
          this.persistedOnLeave = true;
          void this.router.navigate(next === null ? ['/label/review'] : ['/label/items', next]);
        },
        error: (error: unknown) => {
          this.saving.set(false);
          // The block is gone (given to someone else, or this person holds another one): offer a new block.
          this.blockLost.set(
            problemSlug(problemOf(error)) === 'reservation-expired' ||
              (error instanceof HttpErrorResponse && error.status === 404),
          );
          this.toast.error(this.messageOf(error));
        },
      });
  }

  /**
   * Spec 061: a complete answer is stored as a draft when the rater leaves the item, including
   * when they return to confirmation. Incomplete answers stay on the page, as before.
   */
  persistBeforeLeave(): Observable<boolean> {
    if (this.skipPersistOnLeave || this.persistedOnLeave || this.cancelling() || this.blockLost()) {
      return of(true);
    }
    const item = this.item();
    const impact = this.impact();
    const operation = this.operation();
    if (
      !item ||
      !impact ||
      !operation ||
      !isAllowedPair(impact, operation) ||
      this.comment().length > COMMENT_MAX_LENGTH
    ) {
      return of(true);
    }
    const href = Links.of(item).href('save-response');
    if (!href) {
      this.toast.error(unexpectedErrorMessage());
      return of(false);
    }
    this.saving.set(true);
    const position = item.position;
    return this.labels
      .saveResponse(href, {
        changeImpact: impact,
        maintenanceOperation: operation,
        comment: this.comment().length > 0 ? this.comment() : null,
      })
      .pipe(
        tap((task) => {
          this.language.clearUnsaved(unsavedKey(task.id, position));
          this.persistedOnLeave = true;
          this.saving.set(false);
        }),
        map(() => true),
        catchError((error: unknown) => {
          this.saving.set(false);
          this.blockLost.set(
            problemSlug(problemOf(error)) === 'reservation-expired' ||
              (error instanceof HttpErrorResponse && error.status === 404),
          );
          this.toast.error(this.messageOf(error));
          return of(false);
        }),
      );
  }

  /** Keeps a complete answer in the tab if the route guard did not store it (spec 061). */
  private stashUnsavedIfNeeded(): void {
    if (this.skipPersistOnLeave || this.persistedOnLeave || this.cancelling() || this.blockLost()) {
      return;
    }
    const item = this.item();
    const impact = this.impact();
    const operation = this.operation();
    if (!item || !impact || !operation || !isAllowedPair(impact, operation)) {
      return;
    }
    const taskId = this.labels.task()?.id ?? 0;
    this.language.saveUnsaved(unsavedKey(taskId, item.position), {
      impact,
      operation,
      comment: this.comment(),
    });
  }

  private show(item: ItemBody): void {
    this.persistedOnLeave = false;
    this.item.set(item);
    const taskId = this.labels.task()?.id ?? 0;
    const key = unsavedKey(taskId, item.position);
    const unsaved = this.language.takeUnsaved(key);
    const impactRaw = unsaved ? unsaved['impact'] : item.draft?.changeImpact;
    const operationRaw = unsaved ? unsaved['operation'] : item.draft?.maintenanceOperation;
    const impact = isChangeImpact(impactRaw) ? impactRaw : null;
    const operation = isMaintenanceOperation(operationRaw) ? operationRaw : null;
    this.impact.set(impact);
    this.operation.set(impact && operation && !isAllowedPair(impact, operation) ? null : operation);
    this.comment.set((unsaved ? unsaved['comment'] : item.draft?.comment) ?? '');
    runInInjectionContext(this.injector, () =>
      this.language.keepOnSwitch(key, () => ({
        impact: this.impact() ?? '',
        operation: this.operation() ?? '',
        comment: this.comment(),
      })),
    );
  }

  private messageOf(error: unknown): string {
    return problemMessage(problemOf(error)) ?? unexpectedErrorMessage();
  }
}
