import { formatInt, percent, type Bar } from "@/lib/report";

/** One whole split into parts; a part too narrow for its label prints none (the legend has it). */
export function SegmentedBar({ parts }: { parts: Bar[] }) {
  const total = parts.reduce((s, p) => s + p.value, 0);
  return (
    <>
      <div
        className="seg-bar"
        role="img"
        aria-label={parts.map((p) => `${p.label}: ${formatInt(p.value)}`).join(", ")}
      >
        {parts.map((p, i) => {
          const share = total ? p.value / total : 0;
          return (
            <div
              key={p.label}
              className={`part p${i + 1}`}
              style={{ flex: p.value }}
              title={`${p.label}: ${formatInt(p.value)} (${percent(p.value, total)})`}
            >
              {share >= 0.12 ? percent(p.value, total) : ""}
            </div>
          );
        })}
      </div>
      <ul className="legend">
        {parts.map((p, i) => (
          <li key={p.label}>
            <span className={`key ${i === 0 ? "muted" : i === 1 ? "soft" : "accent"}`} />
            {p.label}: {formatInt(p.value)}
          </li>
        ))}
      </ul>
    </>
  );
}
