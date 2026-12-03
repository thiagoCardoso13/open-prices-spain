import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Price tracker",
  description: "Grocery price history and drop alerts for Spain, built on Open Prices data.",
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
