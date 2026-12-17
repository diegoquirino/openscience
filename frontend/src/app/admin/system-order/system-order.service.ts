import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable, switchMap } from 'rxjs';
import { ENTRY_POINT_URL } from '../../core/entry-point.service';
import { HalResource, Links } from '../../core/hal';

export interface SystemOrder extends HalResource {
  systems: string[];
}

export interface SystemOrderPayload {
  systems: string[];
}

/** Follows `vd:system-order` (spec 051). */
@Injectable({ providedIn: 'root' })
export class SystemOrderService {
  private readonly http = inject(HttpClient);

  load(): Observable<SystemOrder> {
    return this.http.get<HalResource>(ENTRY_POINT_URL).pipe(
      switchMap((entry) => {
        const href = Links.of(entry).href('system-order');
        if (!href) {
          throw new Error('vd:system-order missing');
        }
        return this.http.get<SystemOrder>(href);
      }),
    );
  }

  save(current: SystemOrder, payload: SystemOrderPayload): Observable<SystemOrder> {
    const href = Links.of(current).href('self');
    if (!href) {
      throw new Error('system-order self missing');
    }
    return this.http.put<SystemOrder>(href, payload);
  }
}
