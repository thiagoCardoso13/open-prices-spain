import type { ChainRow, Snapshot } from "./snapshot";

const intFormat = new Intl.NumberFormat("en");

export function formatInt(n: number): string {
  return intFormat.format(n);
}

/** 0.683 -> "68%". Returns "0%" for an empty set, never NaN. */
export function percent(part: number, whole: number): string {
  return whole > 0 ? `${Math.round((part / whole) * 100)}%` : "0%";
}

export type Bar = { label: string; value: number };

/** Keep the `keep` largest rows and fold the rest into one "Other" row. */
export function topWithOther(rows: Bar[], keep: number, otherLabel: string): Bar[] {
  const sorted = [...rows].sort((a, b) => b.value - a.value || a.label.localeCompare(b.label));
  if (sorted.length <= keep) return sorted;
  const tail = sorted.slice(keep);
  const value = tail.reduce((sum, r) => sum + r.value, 0);
  return [...sorted.slice(0, keep), { label: `${otherLabel} (${tail.length})`, value }];
}

/** Same folding for chains, which also carry how many records were usable. */
export function chainsWithOther(rows: ChainRow[], keep: number): ChainRow[] {
  const sorted = [...rows].sort((a, b) => b.records - a.records || a.chain.localeCompare(b.chain));
  if (sorted.length <= keep) return sorted;
  const tail = sorted.slice(keep);
  return [
    ...sorted.slice(0, keep),
    {
      chain: `Other chains (${tail.length})`,
      records: tail.reduce((s, r) => s + r.records, 0),
      usable: tail.reduce((s, r) => s + r.usable, 0),
    },
  ];
}

function monthIndex(month: string): number {
  const [year, m] = month.split("-").map(Number);
  return year * 12 + (m - 1);
}

function monthKey(index: number): string {
  const year = Math.floor(index / 12);
  return `${year}-${String((index % 12) + 1).padStart(2, "0")}`;
}

export function monthLabel(month: string): string {
  const [year, m] = month.split("-").map(Number);
  const names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  return `${names[m - 1]} ${year}`;
}

/**
 * The last `months` calendar months ending at `asOf`, with zeros for empty months, plus how many
 * records fall before the window (so they are not silently dropped from the picture).
 */
export function monthWindow(
  byMonth: { month: string; records: number }[],
  asOf: string,
  months = 36,
): { series: Bar[]; older: number } {
  const end = monthIndex(asOf.slice(0, 7));
  const start = end - months + 1;
  const counts = new Map(byMonth.map((r) => [monthIndex(r.month), r.records]));
  const series: Bar[] = [];
  for (let i = start; i <= end; i++) {
    series.push({ label: monthKey(i), value: counts.get(i) ?? 0 });
  }
  const older = byMonth.filter((r) => monthIndex(r.month) < start).reduce((s, r) => s + r.records, 0);
  return { series, older };
}

/** How many observations the products have: the depth a price history would need. */
export function productDepth(products: Snapshot["products"]): Bar[] {
  const two = products.distinct - products.single_observation - products.with_history;
  return [
    { label: "1 observation", value: products.single_observation },
    { label: "2 observations", value: Math.max(two, 0) },
    { label: "3 or more", value: products.with_history },
  ];
}

export type FlagInfo = { label: string; blocking: boolean };

export const FLAGS: Record<string, FlagInfo> = {
  no_quantity: { label: "Package size missing", blocking: true },
  unknown_unit: { label: "Size in an unknown unit", blocking: true },
  no_product: { label: "Category price, no product", blocking: true },
  not_eur: { label: "Price not in euros", blocking: true },
  implausible_price: { label: "Price over 100 € or not positive", blocking: true },
  price_outlier: { label: "Unit price far from the rest", blocking: true },
  not_supermarket: { label: "Place is not a supermarket", blocking: false },
  discounted: { label: "Discounted price", blocking: false },
  no_postcode: { label: "Postcode missing or invalid", blocking: false },
  no_date: { label: "Date missing", blocking: false },
};

export function flagRows(counts: Record<string, number>): (Bar & FlagInfo & { flag: string })[] {
  return Object.entries(counts)
    .map(([flag, value]) => ({
      flag,
      value,
      label: FLAGS[flag]?.label ?? flag,
      blocking: FLAGS[flag]?.blocking ?? false,
    }))
    .sort((a, b) => Number(b.blocking) - Number(a.blocking) || b.value - a.value);
}
