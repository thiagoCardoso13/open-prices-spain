import { describe, expect, test } from "vitest";
import {
  chainsWithOther,
  flagRows,
  formatInt,
  monthLabel,
  monthWindow,
  percent,
  productDepth,
  topWithOther,
} from "./report";
import { parseSnapshot } from "./snapshot";
import raw from "../../public/data/coverage.json";

describe("numbers", () => {
  test("percent rounds and survives an empty set", () => {
    expect(percent(832, 1220)).toBe("68%");
    expect(percent(0, 0)).toBe("0%");
  });
  test("formatInt groups thousands", () => {
    expect(formatInt(1220)).toBe("1,220");
  });
});

describe("topWithOther", () => {
  const rows = [
    { label: "b", value: 5 },
    { label: "a", value: 5 },
    { label: "c", value: 3 },
    { label: "d", value: 2 },
    { label: "e", value: 1 },
  ];
  test("folds the tail and keeps the total", () => {
    const out = topWithOther(rows, 2, "Other");
    expect(out.map((r) => r.label)).toEqual(["a", "b", "Other (3)"]);
    expect(out.reduce((s, r) => s + r.value, 0)).toBe(16);
  });
  test("adds no row when everything fits", () => {
    expect(topWithOther(rows, 5, "Other")).toHaveLength(5);
  });
});

test("chainsWithOther sums records and usable", () => {
  const rows = [
    { chain: "A", records: 10, usable: 8 },
    { chain: "B", records: 5, usable: 4 },
    { chain: "C", records: 2, usable: 1 },
    { chain: "D", records: 1, usable: 1 },
  ];
  expect(chainsWithOther(rows, 2)[2]).toEqual({ chain: "Other chains (2)", records: 3, usable: 2 });
});

describe("monthWindow", () => {
  const byMonth = [
    { month: "2020-05", records: 4 },
    { month: "2026-10", records: 7 },
    { month: "2026-12", records: 2 },
  ];
  test("fills empty months and counts what falls before the window", () => {
    const { series, older } = monthWindow(byMonth, "2026-12-04", 3);
    expect(series).toEqual([
      { label: "2026-10", value: 7 },
      { label: "2026-11", value: 0 },
      { label: "2026-12", value: 2 },
    ]);
    expect(older).toBe(4);
  });
  test("crosses a year boundary", () => {
    const { series } = monthWindow([], "2026-02-01", 3);
    expect(series.map((r) => r.label)).toEqual(["2025-12", "2026-01", "2026-02"]);
  });
  test("labels", () => {
    expect(monthLabel("2026-11")).toBe("Nov 2026");
  });
});

test("productDepth parts add up to the distinct products", () => {
  const parts = productDepth({
    distinct: 100,
    single_observation: 80,
    with_history: 5,
    in_several_chains: 9,
  });
  expect(parts.map((p) => p.value)).toEqual([80, 15, 5]);
});

test("flagRows lists blocking flags first, each group by count", () => {
  const rows = flagRows({ discounted: 50, not_eur: 8, no_quantity: 300, mystery: 2 });
  expect(rows.map((r) => r.flag)).toEqual(["no_quantity", "not_eur", "discounted", "mystery"]);
  expect(rows[0].blocking).toBe(true);
});

describe("the committed snapshot", () => {
  const snap = parseSnapshot(raw);
  test("parses and adds up", () => {
    expect(snap.by_chain.reduce((s, r) => s + r.records, 0)).toBe(snap.records);
    expect(snap.by_province.reduce((s, r) => s + r.records, 0)).toBe(snap.records);
    expect(snap.usable).toBeLessThanOrEqual(snap.records);
  });
  test("product depth adds up to the distinct products", () => {
    const total = productDepth(snap.products).reduce((s, p) => s + p.value, 0);
    expect(total).toBe(snap.products.distinct);
  });
});

describe("parseSnapshot", () => {
  test.each([null, 5, {}, { ...raw, records: "x" }, { ...raw, by_chain: null }, { ...raw, as_of: "?" }])(
    "rejects %j",
    (bad) => {
      expect(() => parseSnapshot(bad)).toThrow();
    },
  );
});
