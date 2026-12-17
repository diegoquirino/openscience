import { Component, inject, OnInit, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { problemMessage, problemOf, unexpectedErrorMessage } from '../../core/problem-messages';
import { ToastService } from '../../core/toast.service';
import { SystemOrder, SystemOrderService } from './system-order.service';

/** Administrator reorder of systems for next-task priority (spec 051). */
@Component({
  selector: 'app-system-order',
  imports: [MatButtonModule, MatIconModule, RouterLink],
  templateUrl: './system-order.component.html',
  styleUrl: './system-order.component.scss',
})
export class SystemOrderComponent implements OnInit {
  private readonly api = inject(SystemOrderService);
  private readonly toast = inject(ToastService);

  protected readonly loading = signal(true);
  protected readonly busy = signal(false);
  protected readonly resource = signal<SystemOrder | null>(null);
  protected systems: string[] = [];

  ngOnInit(): void {
    this.reload();
  }

  protected moveUp(index: number): void {
    if (index <= 0) {
      return;
    }
    const next = [...this.systems];
    [next[index - 1], next[index]] = [next[index], next[index - 1]];
    this.systems = next;
  }

  protected moveDown(index: number): void {
    if (index >= this.systems.length - 1) {
      return;
    }
    const next = [...this.systems];
    [next[index], next[index + 1]] = [next[index + 1], next[index]];
    this.systems = next;
  }

  protected save(): void {
    const current = this.resource();
    if (!current || this.busy()) {
      return;
    }
    this.busy.set(true);
    this.api.save(current, { systems: this.systems }).subscribe({
      next: (saved) => {
        this.resource.set(saved);
        this.systems = [...saved.systems];
        this.busy.set(false);
        this.toast.success($localize`:@@systemOrder.saved:System evaluation order saved.`);
      },
      error: (err) => {
        this.busy.set(false);
        this.showError(err);
      },
    });
  }

  private reload(): void {
    this.loading.set(true);
    this.api.load().subscribe({
      next: (order) => {
        this.resource.set(order);
        this.systems = [...order.systems];
        this.loading.set(false);
      },
      error: (err) => {
        this.loading.set(false);
        this.showError(err);
      },
    });
  }

  private showError(err: unknown): void {
    const problem = problemOf(err);
    this.toast.error(problem ? (problemMessage(problem) ?? unexpectedErrorMessage()) : unexpectedErrorMessage());
  }
}
