import { Component } from '@angular/core';
import { TestBed } from '@angular/core/testing';
import { SyncScrollDirective } from './sync-scroll.directive';

@Component({
  imports: [SyncScrollDirective],
  template: `
    <div appSyncScroll>
      <div class="usecase" style="height: 40px; overflow: auto">
        <div style="height: 200px">a</div>
      </div>
      <div class="usecase" style="height: 40px; overflow: auto">
        <div style="height: 200px">b</div>
      </div>
    </div>
  `,
})
class HostComponent {}

describe('SyncScrollDirective', () => {
  it('mirrors scrollTop from one usecase pane to the other', async () => {
    const fixture = TestBed.createComponent(HostComponent);
    fixture.detectChanges();
    await fixture.whenStable();
    // afterNextRender runs after the first CD; flush microtasks / animation frame.
    await new Promise((resolve) => setTimeout(resolve, 0));

    const panes = fixture.nativeElement.querySelectorAll('.usecase') as NodeListOf<HTMLElement>;
    expect(panes).toHaveLength(2);

    panes[0].scrollTop = 50;
    panes[0].dispatchEvent(new Event('scroll'));

    expect(panes[1].scrollTop).toBe(50);
  });
});
