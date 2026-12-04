import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Open Prices Spain: data quality and coverage",
  description: "How well crowdsourced grocery prices cover Spain: coverage, gaps and data quality.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <main>{children}</main>
        <footer>
          Price data from{" "}
          <a href="https://prices.openfoodfacts.org">Open Prices</a> (Open Food Facts), licensed{" "}
          <a href="https://opendatacommons.org/licenses/odbl/1-0/">ODbL</a>. Prices are
          crowdsourced, so coverage varies by product and store.
        </footer>
      </body>
    </html>
  );
}
