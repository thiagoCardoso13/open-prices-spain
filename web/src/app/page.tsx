import { Bars } from "@/components/Bars";
import { DataTable } from "@/components/DataTable";
import { MonthColumns } from "@/components/MonthColumns";
import { SegmentedBar } from "@/components/SegmentedBar";
import {
  chainsWithOther,
  flagRows,
  formatInt,
  monthLabel,
  monthWindow,
  percent,
  productDepth,
  topWithOther,
} from "@/lib/report";
import { parseSnapshot } from "@/lib/snapshot";
import raw from "../../public/data/coverage.json";

const snap = parseSnapshot(raw);

export default function Home() {
  const chains = chainsWithOther(snap.by_chain, 10);
  const provinces = topWithOther(
    snap.by_province.map((p) => ({ label: p.province, value: p.records })),
    12,
    "Other provinces",
  );
  const { series, older } = monthWindow(snap.by_month, snap.as_of, 36);
  const peak = series.reduce((a, b) => (b.value > a.value ? b : a));
  const flags = flagRows(snap.flag_counts);
  const depth = productDepth(snap.products);
  const asOf = new Date(snap.as_of).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });

  return (
    <>
      <h1>Open Prices Spain</h1>
      <p className="lead">
        How well does crowdsourced grocery price data cover Spain? A report on the records in{" "}
        <a href={snap.source.url}>Open Prices</a>, with their quality problems and gaps. Snapshot
        of {asOf}. It describes contributions, not market prices: no chain is claimed cheaper.
      </p>

      <div className="hero">
        <div className="value">{formatInt(snap.usable)}</div>
        <div className="of">
          of {formatInt(snap.records)} records ({percent(snap.usable, snap.records)}) can be used to
          compare unit prices
        </div>
      </div>

      <ul className="tiles">
        <li className="tile">
          <div className="label">Distinct products</div>
          <div className="num">{formatInt(snap.products.distinct)}</div>
          <div className="note">{formatInt(snap.products.single_observation)} seen only once</div>
        </li>
        <li className="tile">
          <div className="label">Products with a history</div>
          <div className="num">{formatInt(snap.products.with_history)}</div>
          <div className="note">3 or more observations</div>
        </li>
        <li className="tile">
          <div className="label">Products in several chains</div>
          <div className="num">{formatInt(snap.products.in_several_chains)}</div>
          <div className="note">the only ones that can be compared</div>
        </li>
        <li className="tile">
          <div className="label">Added in the last year</div>
          <div className="num">{percent(snap.freshness.last_12_months, snap.records)}</div>
          <div className="note">{formatInt(snap.freshness.last_12_months)} records</div>
        </li>
      </ul>

      <section>
        <h2>Records by chain</h2>
        <p>
          Banners of one chain are merged (Carrefour Express and Market count as Carrefour; Supeco
          stays apart). The gray part is excluded from comparisons.
        </p>
        <ul className="legend">
          <li><span className="key accent" />Usable</li>
          <li><span className="key muted" />Excluded by a quality flag</li>
        </ul>
        <Bars
          split
          rows={chains.map((c) => ({ label: c.chain, total: c.records, usable: c.usable }))}
        />
        <DataTable
          caption="Records by chain"
          head={["Chain", "Records", "Usable"]}
          rows={chains.map((c) => [c.chain, c.records, c.usable])}
        />
      </section>

      <section>
        <h2>Records by province</h2>
        <p>
          The province comes from the shop&apos;s postcode, because the source has no such field.
          Coverage is far from even across the country.
        </p>
        <Bars rows={provinces.map((p) => ({ label: p.label, total: p.value }))} />
        <DataTable
          caption="Records by province"
          head={["Province", "Records"]}
          rows={provinces.map((p) => [p.label, p.value])}
        />
      </section>

      <section>
        <h2>Contributions by month</h2>
        <p>Records by the date the price was seen, last 36 months.</p>
        <p className="peak">
          Busiest month: {monthLabel(peak.label)} with {formatInt(peak.value)} records.
          {older > 0 && ` ${formatInt(older)} older records are not drawn.`}
        </p>
        <MonthColumns series={series} />
        <DataTable
          caption="Records by month"
          head={["Month", "Records"]}
          rows={series.filter((r) => r.value > 0).map((r) => [monthLabel(r.label), r.value])}
        />
      </section>

      <section>
        <h2>Why there is no price history</h2>
        <p>
          A history needs at least three observations of the same product. Most products here have
          one.
        </p>
        <SegmentedBar parts={depth} />
      </section>

      <section>
        <h2>Data quality flags</h2>
        <p>
          A record can carry several flags, so the counts overlap. Flags marked{" "}
          <span className="flag blocking">excludes</span> remove the record from comparisons; the
          others only describe it.
        </p>
        <Bars
          rows={flags.map((f) => ({
            label: f.label,
            total: f.value,
            note: f.blocking ? "excludes" : "info",
          }))}
        />
        <p className="muted" style={{ marginTop: "0.75rem" }}>
          {formatInt(snap.rejected)} records were too broken to read (no id or price) and{" "}
          {formatInt(snap.duplicates_skipped)} duplicates were skipped.
        </p>
      </section>

      <section>
        <h2>Where one more price helps most</h2>
        <p>
          Products already in the data with one or two observations, closest to a history first. One
          more price for each of the first rows would give it one.
        </p>
        <div className="scroll">
          <table>
            <thead>
              <tr>
                <th>Product</th>
                <th className="n">Seen</th>
                <th className="n">More needed</th>
                <th>Chains</th>
              </tr>
            </thead>
            <tbody>
              {snap.most_needed.map((p) => (
                <tr key={p.code}>
                  <td>
                    <a href={`https://prices.openfoodfacts.org/products/${p.code}`}>{p.name}</a>
                  </td>
                  <td className="n">{p.observations}</td>
                  <td className="n">{p.needs}</td>
                  <td>{p.chains.join(", ")}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section>
        <h2>Method and limits</h2>
        <ul className="method">
          <li>
            Source: all Spanish records of Open Prices, read through its public API with a polite
            client (see the repository).
          </li>
          <li>
            A record is <em>usable</em> when it has a euro price up to 100 €, a product, a known
            package size and no outlier unit price. Discounts are kept but flagged.
          </li>
          <li>
            Open Prices is crowdsourced and small for Spain, so these figures describe who
            contributed, not what supermarkets charge.
          </li>
          <li>
            Supermarket sites were not scraped: Mercadona&apos;s <code>robots.txt</code> disallows
            its API and other chains forbid it.
          </li>
        </ul>
      </section>
    </>
  );
}
