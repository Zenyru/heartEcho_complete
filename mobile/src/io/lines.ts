// Bluetooth delivers text in small pieces that can cut a line in half ("BP" … "M:72\n").
// This glues the pieces back together and hands out whole lines.
export class LineReader {
  private rest = "";
  constructor(private onLine: (line: string) => void) {}
  push(text: string) {
    const parts = (this.rest + text).split("\n");
    this.rest = (parts.pop() ?? "").slice(-200); // half a line → wait for the rest (and never grow forever)
    for (const line of parts) this.onLine(line);
  }
  reset() {
    this.rest = "";
  }
}
