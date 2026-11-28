const WAIT_MS = 300;
const HOLD_MS = 250;

export class Late {
  private on = false;
  private since = 0;
  private timer = 0;

  constructor(private readonly repaint: () => void) {}

  show(busy: boolean): boolean {
    if (busy) {
      if (this.on) {
        this.stop();
        return true;
      }
      if (!this.timer) {
        this.timer = window.setTimeout(() => {
          this.timer = 0;
          this.on = true;
          this.since = performance.now();
          this.repaint();
        }, WAIT_MS);
      }
      return false;
    }
    this.stop();
    if (!this.on) return false;
    const left = HOLD_MS - (performance.now() - this.since);
    if (left <= 0) {
      this.on = false;
      return false;
    }
    this.timer = window.setTimeout(() => {
      this.timer = 0;
      this.on = false;
      this.repaint();
    }, left);
    return true;
  }

  private stop(): void {
    window.clearTimeout(this.timer);
    this.timer = 0;
  }
}
