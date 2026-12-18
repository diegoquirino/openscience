import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable, switchMap } from 'rxjs';
import { ENTRY_POINT_URL } from '../../core/entry-point.service';
import { HalResource, Links } from '../../core/hal';

export interface BlockSizeResource extends HalResource {
  blockSize: number;
  allowed: number[];
  recalculatedItemCount?: number | null;
  createdBlockCount?: number | null;
}

export interface BlockSizePayload {
  blockSize: number;
  recalculateUnlabeled?: boolean;
}

/** Follows `vd:block-size` (spec 054). */
@Injectable({ providedIn: 'root' })
export class BlockSizeService {
  private readonly http = inject(HttpClient);

  load(): Observable<BlockSizeResource> {
    return this.http.get<HalResource>(ENTRY_POINT_URL).pipe(
      switchMap((entry) => {
        const href = Links.of(entry).href('block-size');
        if (!href) {
          throw new Error('vd:block-size missing');
        }
        return this.http.get<BlockSizeResource>(href);
      }),
    );
  }

  save(current: BlockSizeResource, payload: BlockSizePayload): Observable<BlockSizeResource> {
    const href = Links.of(current).href('self');
    if (!href) {
      throw new Error('block-size self missing');
    }
    return this.http.put<BlockSizeResource>(href, payload);
  }
}
