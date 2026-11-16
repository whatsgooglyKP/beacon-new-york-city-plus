import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
const exists = fs.existsSync(new URL("../src/domain.js", import.meta.url));
test("approved domain model exists", () =>
  assert.ok(exists, "screening/review/export model is not implemented"));
if (exists) {
  const m = await import("../src/domain.js");
  const { tracts: rawTracts } = JSON.parse(
    fs.readFileSync(new URL("../public/data/tracts.json", import.meta.url)),
  );
  const { rows: gapRows } = JSON.parse(
    fs.readFileSync(new URL("../public/data/snap_gap.json", import.meta.url)),
  );
  const gapById = new Map(gapRows.map((r) => [r.geoid, r]));
  const tracts = rawTracts.map((t) => ({ ...t, snap_gap: gapById.get(t.geoid) }));
  test("real baseline has 2327 tracts and 15 SNAP-gap shortlist flags", () => {
    assert.equal(tracts.length, 2327);
    const rows = m.candidates(tracts, "sd", false);
    assert.equal(rows.length, 15);
    assert.ok(rows.every((t) => t.snap_gap?.label === "likely under-enrolled"));
    assert.equal(rows[0].geoid, "36081086100"); // largest shortfall: East Flushing
    assert.ok(rows.some((t) => t.geoid === "36061017800")); // East Harlem North
    // ranked most-negative gap first
    for (let i = 1; i < rows.length; i++)
      assert.ok(m.gapPp(rows[i - 1]) <= m.gapPp(rows[i]));
  });
  test("distance and conservative controls do not change the SNAP-gap shortlist", () => {
    assert.equal(m.candidates(tracts, "sd", true).length, 15);
    assert.equal(m.candidates(tracts, "dd", false).length, 15);
    assert.equal(m.candidates(tracts, "dd", true).length, 15);
  });
  test("East Harlem evidence is exact and sample size is not invented", () => {
    const t = tracts.find((x) => x.geoid === "36061017800");
    assert.equal(t.poverty_pct, 29.9);
    assert.equal(t.poverty_moe_pp, 11.1);
    assert.equal(t.actual_sample_size, "Not provided");
    assert.equal(t.lila_sd_half_10, 0);
    assert.equal(t.lila_dd_half_10, 0);
    assert.equal(t.official_neighborhood, "East Harlem (North)");
  });
  test("two reviewers disagree without last-write-wins resolution", () => {
    const events = [
      {
        id: "a",
        geoid: "g",
        reviewer: "Organizer",
        kind: "decision",
        decision: "approve",
      },
      {
        id: "b",
        geoid: "g",
        reviewer: "Field reviewer",
        kind: "decision",
        decision: "reject",
      },
    ];
    assert.equal(m.reviewSummary(events, "g").conflict, true);
    assert.equal(m.reviewSummary(events, "g").decisions.length, 2);
  });
  test("same reviewer may revise their own decision while audit is retained", () => {
    const events = [
      { geoid: "g", reviewer: "A", kind: "decision", decision: "reject" },
      { geoid: "g", reviewer: "A", kind: "decision", decision: "approve" },
    ];
    const s = m.reviewSummary(events, "g");
    assert.equal(s.conflict, false);
    assert.equal(s.decisions[0].decision, "approve");
    assert.equal(events.length, 2);
  });
  test("sample briefs are explicitly not operational decisions", () => {
    const t = tracts.find((x) => x.geoid === "36061017800");
    assert.ok(
      m
        .briefHTML(t, { events: [], order: [] }, "sd", false, { demo: true })
        .includes("SAMPLE DEMONSTRATION — not an operational decision"),
    );
  });
  test("manual rank is separate from scientific evidence score", () => {
    const rows = m.candidates(tracts, "dd", false);
    assert.ok(rows.length >= 2);
    const id = rows[1].geoid;
    const sorted = m.orderCandidates(rows, [id]);
    assert.equal(sorted[0].geoid, id);
    assert.equal(sorted[0].poverty_pct, rows[1].poverty_pct);
  });
  test("brief escapes notes, retains sources, and labels observations as unverified", () => {
    const t = tracts.find((x) => x.geoid === "36061017800");
    const events = [
      {
        id: "n",
        geoid: t.geoid,
        kind: "note",
        reviewer: "Organizer",
        text: "<script>alert(1)</script>",
        at: 0,
      },
    ];
    const html = m.briefHTML(t, { events, order: [] }, "sd", false);
    assert.ok(html.includes("29.9%"));
    assert.ok(html.includes("11.1"));
    assert.ok(html.includes("&lt;script&gt;"));
    assert.ok(!html.includes("<script>alert"));
    assert.ok(html.includes("Unverified"));
    assert.ok(html.includes("SNAP-authorized"));
    assert.ok(html.includes("@page"));
  });
}
