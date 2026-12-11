import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { categories, resources, externalResources, filterResources } from "../src/data/educationalResources.js";

const source = (path) => readFileSync(new URL(path, import.meta.url), "utf8");

test("all resources are available by default", () => assert.deepEqual(filterResources(), resources));
test("search ignores case and surrounding whitespace", () => assert.ok(filterResources("  INFLATION  ").some((item) => item.term === "Inflation (CPI)")));
test("unknown search yields no results", () => assert.deepEqual(filterResources("zzzzunknown"), []));
test("each category has resources and filters correctly", () => {
  for (const category of categories) {
    const results = filterResources("", category);
    assert.ok(results.length > 0);
    assert.ok(results.every((item) => item.category === category));
  }
});
test("search and category filters work together", () => {
  assert.equal(filterResources("inflation", "Stock Predictions").length, 0);
  assert.ok(filterResources("inflation", "Economic Indicators").length > 0);
});
test("multiword search and clearing filters work", () => {
  assert.ok(filterResources("federal funds").some((item) => item.term === "Federal Funds Rate"));
  assert.equal(filterResources("", "All topics").length, resources.length);
});
test("external resources use expected HTTPS domains", () => {
  assert.deepEqual(externalResources.map((item) => new URL(item.url).hostname), ["www.investor.gov", "www.finra.org", "fred.stlouisfed.org"]);
  assert.ok(externalResources.every((item) => new URL(item.url).protocol === "https:"));
});
test("education route and dashboard navigation are configured", () => {
  assert.match(source("../src/App.jsx"), /path="\/education" element=\{<EducationalResources \/>\}/);
  assert.match(source("../src/pages/Dashboard.jsx"), /to="\/education"/);
  assert.match(source("../src/pages/EducationalResources.jsx"), /to="\/dashboard"/);
});
test("page includes disclaimer and safe external link attributes", () => {
  const page = source("../src/pages/EducationalResources.jsx");
  assert.match(page, /Educational disclaimer/);
  assert.match(page, /rel="noopener noreferrer"/);
});
