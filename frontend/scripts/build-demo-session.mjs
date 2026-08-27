#!/usr/bin/env node
// Convert a raw ideation session log into the demo replay fixture.
//
// The demo (`features/demo`) replays a recorded user-test session entirely on
// the frontend. Raw logs (from `user_research/log/` or a session download) carry
// extra/volatile fields; this script normalizes one into the minimal, validated
// shape the replay expects and writes it to `demoSession.json`.
//
// Usage:
//   node scripts/build-demo-session.mjs <input-log.json> [output.json]
//   npm run demo:build -- <input-log.json>
//
// Defaults the output to src/features/demo/demoSession.json.

import { readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const DEFAULT_OUTPUT = resolve(__dirname, "../src/features/demo/demoSession.json");

// Only these fields are read by the replay; everything else is dropped.
const KEPT_FIELDS = [
  "schema_version",
  "session_id",
  "condition",
  "language",
  "final_mode",
  "summary",
  "graph",
  "chat_history",
  "events",
];

// A trailing "summarize what we have so far" turn is the wrap-up summary
// feature, not part of the ideation chat — drop it from the replay by default.
const SUMMARY_REQUEST_RE = /(요약|summary|recap)/i;

const REPLAYED_EVENT_TYPES = new Set([
  "session_started",
  "user_message_sent",
  "assistant_response_received",
  "auto_action_triggered",
  "node_candidate_accepted",
  "node_created",
  "node_updated",
  "node_deleted",
  "edge_created",
  "edge_deleted",
  "session_finished",
]);

function fail(message) {
  console.error(`✗ ${message}`);
  process.exit(1);
}

function validate(log) {
  if (typeof log !== "object" || log === null) fail("log is not an object");
  if (!Array.isArray(log.events) || log.events.length === 0) {
    fail("log.events is missing or empty");
  }
  if (!log.graph || !Array.isArray(log.graph.nodes) || !Array.isArray(log.graph.edges)) {
    fail("log.graph.nodes / log.graph.edges are missing");
  }
  if (!Array.isArray(log.chat_history)) fail("log.chat_history is missing");

  // Every final node needs a position so the canvas can place it.
  for (const node of log.graph.nodes) {
    if (!node.position || typeof node.position.x !== "number") {
      fail(`graph node ${node.id} is missing a numeric position`);
    }
  }

  // Every final edge must reference nodes that exist in the final graph.
  const nodeIds = new Set(log.graph.nodes.map((n) => n.id));
  for (const edge of log.graph.edges) {
    if (!nodeIds.has(edge.source) || !nodeIds.has(edge.target)) {
      fail(`graph edge ${edge.id} references a node not in graph.nodes`);
    }
  }
}

// Removes the final "summary so far" exchange: the last user message that reads
// as a summary request, plus the AI summary reply that follows it. Canvas events
// in between (node/edge changes) are preserved. Mutates `log` in place and
// reports what was dropped. No-op when no such trailing exchange exists.
function stripTrailingSummary(log) {
  const events = log.events;

  // Last user message that looks like a summary request.
  let userIdx = -1;
  for (let i = events.length - 1; i >= 0; i--) {
    if (events[i].event_type !== "user_message_sent") continue;
    const message = String(events[i].payload?.message ?? "");
    if (SUMMARY_REQUEST_RE.test(message)) userIdx = i;
    break; // only consider the final user turn
  }
  if (userIdx === -1) return;

  // First assistant response after it = the generated summary.
  let assistantIdx = -1;
  for (let i = userIdx + 1; i < events.length; i++) {
    if (events[i].event_type === "assistant_response_received") {
      assistantIdx = i;
      break;
    }
  }

  const dropIds = new Set([events[userIdx].event_id]);
  if (assistantIdx !== -1) dropIds.add(events[assistantIdx].event_id);

  const userText = String(events[userIdx].payload?.message ?? "");
  const assistantText =
    assistantIdx !== -1 ? String(events[assistantIdx].payload?.text ?? "") : null;

  log.events = events.filter((e) => !dropIds.has(e.event_id));

  // Keep chat_history (unused by the replay, but bundled) consistent.
  if (Array.isArray(log.chat_history)) {
    log.chat_history = log.chat_history.filter(
      (m) =>
        !(m.role === "user" && m.text === userText) &&
        !(assistantText !== null && m.role === "assistant" && m.text === assistantText),
    );
  }

  console.log("  ✂ Dropped trailing summary exchange:");
  console.log(`      user:      ${JSON.stringify(userText.slice(0, 50))}`);
  if (assistantText !== null) {
    console.log(`      assistant: ${JSON.stringify(assistantText.slice(0, 50))}…`);
  }
}

function summarize(log) {
  const counts = {};
  let unknown = 0;
  for (const event of log.events) {
    counts[event.event_type] = (counts[event.event_type] ?? 0) + 1;
    if (!REPLAYED_EVENT_TYPES.has(event.event_type)) unknown += 1;
  }
  console.log(`  condition: ${log.condition}   language: ${log.language}   final_mode: ${log.final_mode}`);
  console.log(`  events: ${log.events.length}   nodes: ${log.graph.nodes.length}   edges: ${log.graph.edges.length}`);
  console.log("  event types:");
  for (const [type, count] of Object.entries(counts).sort((a, b) => b[1] - a[1])) {
    const note = REPLAYED_EVENT_TYPES.has(type) ? "" : "  (not replayed)";
    console.log(`    ${String(count).padStart(3)} ${type}${note}`);
  }
  if (unknown > 0) {
    console.warn(`  ⚠ ${unknown} event(s) of unrecognized type will be ignored during replay.`);
  }
}

function main() {
  const args = process.argv.slice(2);
  const keepSummary = args.includes("--keep-summary");
  const [inputArg, outputArg] = args.filter((a) => !a.startsWith("--"));
  if (!inputArg) {
    fail(
      "missing input. Usage: node scripts/build-demo-session.mjs <input-log.json> [output.json] [--keep-summary]",
    );
  }

  const inputPath = resolve(process.cwd(), inputArg);
  const outputPath = outputArg ? resolve(process.cwd(), outputArg) : DEFAULT_OUTPUT;

  let raw;
  try {
    raw = JSON.parse(readFileSync(inputPath, "utf8"));
  } catch (err) {
    fail(`could not read/parse ${inputPath}: ${err.message}`);
  }

  validate(raw);

  const normalized = {};
  for (const field of KEPT_FIELDS) {
    if (field in raw) normalized[field] = raw[field];
  }

  console.log(`Converting ${inputPath}`);
  if (!keepSummary) stripTrailingSummary(normalized);
  summarize(normalized);

  writeFileSync(outputPath, `${JSON.stringify(normalized, null, 2)}\n`, "utf8");
  console.log(`✓ Wrote demo fixture → ${outputPath}`);
}

main();
