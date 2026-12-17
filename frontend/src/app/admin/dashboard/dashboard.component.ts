import { DatePipe, PercentPipe } from '@angular/common';
import { Component, computed, inject, OnInit, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatExpansionModule } from '@angular/material/expansion';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { skillLabel } from '../../core/labels/skill-labels';
import { problemMessage, problemOf, unexpectedErrorMessage } from '../../core/problem-messages';
import { ToastService } from '../../core/toast.service';
import { DashboardService, DashboardView, LabelChoice, ProgressRow } from './dashboard.service';

/** The administrator's read-only progress snapshot, reached through the HAL link `vd:dashboard` (spec 010 / 053). */
@Component({
  selector: 'app-dashboard',
  imports: [DatePipe, PercentPipe, MatButtonModule, MatExpansionModule, MatIconModule, RouterLink],
  templateUrl: './dashboard.component.html',
  styleUrl: './dashboard.component.scss',
})
export class DashboardComponent implements OnInit {
  private readonly dashboard = inject(DashboardService);
  private readonly toast = inject(ToastService);

  protected readonly loading = signal(true);
  protected readonly view = signal<DashboardView | null>(null);

  /** No item was imported: every number is zero and the screen offers the Import. */
  protected readonly empty = computed(() => (this.view()?.snapshot.progress[0]?.items ?? 0) === 0);

  /** Overall progress row (system/batch null), used by the summary metric cards. */
  protected readonly overall = computed<ProgressRow | null>(() => this.view()?.snapshot.progress[0] ?? null);

  protected readonly freeTasks = computed(() => {
    const row = this.overall();
    return row ? row.role1.free + row.role2.free : 0;
  });

  protected readonly inProgressTasks = computed(() => {
    const row = this.overall();
    return row ? row.role1.inProgress + row.role2.inProgress : 0;
  });

  protected readonly completedTasks = computed(() => {
    const row = this.overall();
    return row ? row.role1.completed + row.role2.completed : 0;
  });

  protected readonly completedPercent = computed(() => {
    const total = this.freeTasks() + this.inProgressTasks() + this.completedTasks();
    return total === 0 ? 0 : this.completedTasks() / total;
  });

  protected readonly skills = computed(() =>
    Object.entries(this.view()?.snapshot.participants.bySkill ?? {}).map(([code, total]) => ({
      code,
      label: skillLabel(code),
      total,
    })),
  );

  /** Formats impact+operation for the compact preview cell. */
  protected labelCell(choice: LabelChoice | null): string {
    return choice ? `${choice.changeImpact} · ${choice.maintenanceOperation}` : '—';
  }

  ngOnInit(): void {
    this.load();
  }

  /** Reads the snapshot again from the same link; the page itself is not reloaded. */
  protected refresh(): void {
    this.load();
  }

  private load(): void {
    this.loading.set(true);
    this.dashboard.load().subscribe({
      next: (view) => {
        this.loading.set(false);
        this.view.set(view);
      },
      error: (error: unknown) => {
        this.loading.set(false);
        const problem = problemOf(error);
        this.toast.error(problem ? (problemMessage(problem) ?? unexpectedErrorMessage()) : unexpectedErrorMessage());
      },
    });
  }
}
