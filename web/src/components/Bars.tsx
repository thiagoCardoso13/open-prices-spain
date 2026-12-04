import { formatInt, percent } from "@/lib/report";

export type BarRow = { label: string; total: number; usable?: number; note?: string };

/**
 * Ranked horizontal bars on one baseline. With `usable`, each bar splits into the usable part
 * (accent) and the excluded part (gray), separated by a 2px gap. Values sit at the bar tip.
 */
export function Bars({ rows, split = false }: { rows: BarRow[]; split?: boolean }) {
  const max = Math.max(1, ...rows.map((r) => r.total));
  return (
    <ul className="bars">
      {rows.map((r) => {
        const width = (r.total / max) * 100;
        const usable = split ? Math.min(r.usable ?? 0, r.total) : r.total;
        const rest = r.total - usable;
        return (
          <li key={r.label}>
            <span className="name">{r.label}</span>
            <span className="row">
              <span className="track" style={{ width: `${width}%` }} aria-hidden="true">
                {usable > 0 && (
                  <span className="seg accent" style={{ flex: usable }} />
                )}
                {split && rest > 0 && <span className="seg muted" style={{ flex: rest }} />}
              </span>
              <span className="figure">
                {formatInt(r.total)}
                {split && <small> · {percent(usable, r.total)} usable</small>}
                {r.note && <small> · {r.note}</small>}
              </span>
            </span>
          </li>
        );
      })}
    </ul>
  );
}
