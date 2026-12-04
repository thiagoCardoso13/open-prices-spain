export function DataTable({
  caption,
  head,
  rows,
}: {
  caption: string;
  head: string[];
  rows: (string | number)[][];
}) {
  return (
    <details>
      <summary>Table view</summary>
      <div className="scroll">
        <table>
          <caption className="muted" style={{ textAlign: "left" }}>
            {caption}
          </caption>
          <thead>
            <tr>
              {head.map((h, i) => (
                <th key={h} className={i > 0 ? "n" : undefined}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={String(r[0])}>
                {r.map((cell, i) => (
                  <td key={i} className={typeof cell === "number" ? "n" : undefined}>
                    {typeof cell === "number" ? cell.toLocaleString("en") : cell}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </details>
  );
}
