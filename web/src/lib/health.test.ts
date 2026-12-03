import { expect, test } from "vitest";
import { healthPayload } from "./health";

test("health reports ok", () => {
  expect(healthPayload()).toEqual({ status: "ok" });
});
