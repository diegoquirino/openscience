import { afterNextRender, DestroyRef, Directive, ElementRef, inject } from '@angular/core';

/**
 * Mirrors vertical and horizontal scroll among `.usecase` panes under the host
 * (Before/After columns on the item screen, spec 044).
 */
@Directive({
  selector: '[appSyncScroll]',
})
export class SyncScrollDirective {
  private readonly host = inject(ElementRef<HTMLElement>);
  private readonly destroyRef = inject(DestroyRef);
  private syncing = false;
  private readonly cleanups: Array<() => void> = [];

  constructor() {
    afterNextRender(() => this.bind());
    this.destroyRef.onDestroy(() => {
      for (const cleanup of this.cleanups) {
        cleanup();
      }
    });
  }

  private bind(): void {
    const panes = Array.from(this.host.nativeElement.querySelectorAll('.usecase')) as HTMLElement[];
    if (panes.length < 2) {
      return;
    }
    for (const pane of panes) {
      const onScroll = () => this.mirror(pane, panes);
      pane.addEventListener('scroll', onScroll, { passive: true });
      this.cleanups.push(() => pane.removeEventListener('scroll', onScroll));
    }
  }

  private mirror(source: HTMLElement, panes: HTMLElement[]): void {
    if (this.syncing) {
      return;
    }
    this.syncing = true;
    for (const pane of panes) {
      if (pane === source) {
        continue;
      }
      if (pane.scrollTop !== source.scrollTop) {
        pane.scrollTop = source.scrollTop;
      }
      if (pane.scrollLeft !== source.scrollLeft) {
        pane.scrollLeft = source.scrollLeft;
      }
    }
    this.syncing = false;
  }
}
