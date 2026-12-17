import { DatePipe } from '@angular/common';
import { Component, inject, OnInit, signal } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatExpansionModule } from '@angular/material/expansion';
import { MatIconModule } from '@angular/material/icon';
import { RouterLink } from '@angular/router';
import { impactTagClass, operationTagClass } from '../../core/labels/label-code-tag';
import { problemMessage, problemOf, unexpectedErrorMessage } from '../../core/problem-messages';
import { ToastService } from '../../core/toast.service';
import { LabelChoice, LabelPreviewResource, LabelPreviewService } from './label-preview.service';

/** Dedicated admin label preview with colored classification tags (spec 056). */
@Component({
  selector: 'app-label-preview',
  imports: [DatePipe, MatButtonModule, MatExpansionModule, MatIconModule, RouterLink],
  templateUrl: './label-preview.component.html',
  styleUrl: './label-preview.component.scss',
})
export class LabelPreviewComponent implements OnInit {
  private readonly api = inject(LabelPreviewService);
  private readonly toast = inject(ToastService);

  protected readonly loading = signal(true);
  protected readonly resource = signal<LabelPreviewResource | null>(null);
  protected readonly impactTagClass = impactTagClass;
  protected readonly operationTagClass = operationTagClass;

  ngOnInit(): void {
    this.reload();
  }

  protected refresh(): void {
    this.reload();
  }

  protected hasChoice(choice: LabelChoice | null): choice is LabelChoice {
    return choice !== null;
  }

  private reload(): void {
    this.loading.set(true);
    this.api.load().subscribe({
      next: (resource) => {
        this.resource.set(resource);
        this.loading.set(false);
      },
      error: (err) => {
        this.loading.set(false);
        const problem = problemOf(err);
        this.toast.error(problem ? (problemMessage(problem) ?? unexpectedErrorMessage()) : unexpectedErrorMessage());
      },
    });
  }
}
