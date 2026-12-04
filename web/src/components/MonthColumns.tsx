import { formatInt, monthLabel, type Bar } from "@/lib/report";

/** One column per month on a shared zero baseline; hover (title) names the month and value. */
export function MonthColumns({ series }: { series: Bar[] }) {
  const max = Math.max(1, ...series.map((r) => r.value));
  return (
    <>
      <div className="columns" role="img" aria-label="Records contributed per month">
        {series.map((r) => (
          <div
            key={r.label}
            className={`col${r.value === 0 ? " zero" : ""}`}
            style={{ height: `${(r.value / max) * 100}%` }}
            title={`${monthLabel(r.label)}: ${formatInt(r.value)} records`}
          />
        ))}
      </div>
      <div className="axis">
        <span>{monthLabel(series[0].label)}</span>
        <span>{monthLabel(series[series.length - 1].label)}</span>
      </div>
    </>
  );
}
