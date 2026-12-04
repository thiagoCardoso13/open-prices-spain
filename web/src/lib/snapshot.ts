export type ChainRow = { chain: string; records: number; usable: number };

export type Snapshot = {
  as_of: string;
  records: number;
  usable: number;
  rejected: number;
  duplicates_skipped: number;
  flag_counts: Record<string, number>;
  by_chain: ChainRow[];
  by_province: { province: string; records: number }[];
  by_month: { month: string; records: number }[];
  freshness: { last_12_months: number; share: number };
  products: {
    distinct: number;
    single_observation: number;
    with_history: number;
    in_several_chains: number;
  };
  most_needed: {
    code: string;
    name: string;
    observations: number;
    needs: number;
    chains: string[];
  }[];
  source: { name: string; url: string; licence: string; country: string };
};

const NUMBERS = ["records", "usable", "rejected", "duplicates_skipped"] as const;
const LISTS = ["by_chain", "by_province", "by_month", "most_needed"] as const;

/** Check the shape of the JSON the pipeline writes, so a bad file fails the build loudly. */
export function parseSnapshot(value: unknown): Snapshot {
  if (typeof value !== "object" || value === null) throw new Error("snapshot is not an object");
  const s = value as Record<string, unknown>;
  for (const key of NUMBERS) {
    if (typeof s[key] !== "number") throw new Error(`snapshot.${key} must be a number`);
  }
  for (const key of LISTS) {
    if (!Array.isArray(s[key])) throw new Error(`snapshot.${key} must be a list`);
  }
  for (const key of ["flag_counts", "freshness", "products", "source"] as const) {
    if (typeof s[key] !== "object" || s[key] === null) throw new Error(`snapshot.${key} missing`);
  }
  if (typeof s.as_of !== "string" || Number.isNaN(Date.parse(s.as_of))) {
    throw new Error("snapshot.as_of must be a date");
  }
  return value as Snapshot;
}
