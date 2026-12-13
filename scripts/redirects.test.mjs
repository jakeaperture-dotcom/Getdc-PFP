import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import worker from "../worker.js";

const sitemap = readFileSync(new URL("../public/sitemap.xml", import.meta.url), "utf8");
const pages = [...sitemap.matchAll(/<loc>(.*?)<\/loc>/g)].map(match => match[1]);
const env = { ASSETS: { fetch: () => new Response("Page") } };

for (const page of pages) {
  test(`One-hop canonical redirects for ${page}`, async () => {
    const http = page.replace("https:", "http:");
    for (const alias of [http, http + "index.html", page + "index.html"]) {
      const response = await worker.fetch(new Request(alias + "?ref=test"), env);
      assert.equal(response.status, 308);
      assert.equal(response.headers.get("location"), page + "?ref=test");
    }
    const result = await worker.fetch(new Request(page), env);
    assert.equal(result.status, 200);
    assert.equal(await result.text(), "Page");
  });
}

test("Local HTTP previews stay local", async () => {
  const result = await worker.fetch(new Request("http://localhost:8787/"), env);
  assert.equal(result.status, 200);
});
