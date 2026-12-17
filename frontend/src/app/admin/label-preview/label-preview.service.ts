import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable, switchMap } from 'rxjs';
import { ENTRY_POINT_URL } from '../../core/entry-point.service';
import { HalResource, Links } from '../../core/hal';
import { LabelChoice, LabelPreviewRow, LabelPreviewSystem } from '../dashboard/dashboard.service';

export type { LabelChoice, LabelPreviewRow, LabelPreviewSystem };

export interface LabelPreviewResource extends HalResource {
  generatedAt: string;
  systems: LabelPreviewSystem[];
}

/** Follows `vd:label-preview` (spec 056). */
@Injectable({ providedIn: 'root' })
export class LabelPreviewService {
  private readonly http = inject(HttpClient);

  load(): Observable<LabelPreviewResource> {
    return this.http.get<HalResource>(ENTRY_POINT_URL).pipe(
      switchMap((entry) => {
        const href = Links.of(entry).href('label-preview');
        if (!href) {
          throw new Error('vd:label-preview missing');
        }
        return this.http.get<LabelPreviewResource>(href);
      }),
    );
  }
}
