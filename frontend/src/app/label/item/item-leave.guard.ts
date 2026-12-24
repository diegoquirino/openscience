import { CanDeactivateFn } from '@angular/router';
import { Observable } from 'rxjs';

/** Item screen that can store a complete draft before the route changes (spec 061). */
export interface PersistableLabelItem {
  persistBeforeLeave(): Observable<boolean> | boolean;
}

export const persistItemBeforeLeave: CanDeactivateFn<PersistableLabelItem> = (component) =>
  component.persistBeforeLeave();
