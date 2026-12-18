import { Component, inject, OnInit, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatRadioModule } from '@angular/material/radio';
import { RouterLink } from '@angular/router';
import { problemMessage, problemOf, unexpectedErrorMessage } from '../../core/problem-messages';
import { ToastService } from '../../core/toast.service';
import { BlockSizeResource, BlockSizeService } from './block-size.service';

/** Administrator items-per-rater setting (specs 054 and 059). */
@Component({
  selector: 'app-block-size',
  imports: [FormsModule, MatButtonModule, MatIconModule, MatRadioModule, RouterLink],
  templateUrl: './block-size.component.html',
  styleUrl: './block-size.component.scss',
})
export class BlockSizeComponent implements OnInit {
  private readonly api = inject(BlockSizeService);
  private readonly toast = inject(ToastService);

  protected readonly loading = signal(true);
  protected readonly busy = signal(false);
  protected readonly resource = signal<BlockSizeResource | null>(null);
  protected selected = 10;
  protected allowed: number[] = [];
  protected recalculateUnlabeled = false;

  ngOnInit(): void {
    this.reload();
  }

  protected save(): void {
    const current = this.resource();
    if (!current || this.busy()) {
      return;
    }
    this.busy.set(true);
    this.api
      .save(current, { blockSize: this.selected, recalculateUnlabeled: this.recalculateUnlabeled })
      .subscribe({
        next: (saved) => {
          this.resource.set(saved);
          this.selected = saved.blockSize;
          this.allowed = [...saved.allowed];
          this.busy.set(false);
          if (this.recalculateUnlabeled) {
            const moved = saved.recalculatedItemCount ?? 0;
            const created = saved.createdBlockCount ?? 0;
            this.toast.success(
              $localize`:@@blockSize.savedRecalculated:Items per rater saved. Recalculated ${moved}:moved: unlabeled items into ${created}:created: new blocks.`,
            );
            this.recalculateUnlabeled = false;
          } else {
            this.toast.success($localize`:@@blockSize.saved:Items per rater saved.`);
          }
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
      next: (resource) => {
        this.resource.set(resource);
        this.selected = resource.blockSize;
        this.allowed = [...resource.allowed];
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
