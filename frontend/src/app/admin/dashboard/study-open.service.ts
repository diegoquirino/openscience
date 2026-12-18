import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable, switchMap } from 'rxjs';
import { ENTRY_POINT_URL } from '../../core/entry-point.service';
import { HalResource, Links } from '../../core/hal';

export interface StudyOpenResource extends HalResource {
  studyOpen: boolean;
}

/** Follows `vd:study-open` (spec 058). */
@Injectable({ providedIn: 'root' })
export class StudyOpenService {
  private readonly http = inject(HttpClient);

  load(): Observable<StudyOpenResource> {
    return this.http.get<HalResource>(ENTRY_POINT_URL).pipe(
      switchMap((entry) => {
        const href = Links.of(entry).href('study-open');
        if (!href) {
          throw new Error('vd:study-open missing');
        }
        return this.http.get<StudyOpenResource>(href);
      }),
    );
  }

  save(current: StudyOpenResource, studyOpen: boolean): Observable<StudyOpenResource> {
    const href = Links.of(current).href('self');
    if (!href) {
      throw new Error('study-open self missing');
    }
    return this.http.put<StudyOpenResource>(href, { studyOpen });
  }
}
