/**
 * SRT Subtitle Extraction and Natural Language Search - Test Script
 *
 * Tests the full pipeline:
 *   1. Extract subtitles from a YouTube tutorial video via yt-dlp
 *   2. Parse the SRT content into structured blocks
 *   3. Search with natural language queries using Claude
 *
 * Usage:
 *   node test-srt.js
 *
 * Prerequisites:
 *   - yt-dlp installed: pip install yt-dlp
 *   - ANTHROPIC_API_KEY set in .env or environment
 *
 * Tutorial video used:
 *   freeCodeCamp - Python for Beginners Full Course
 *   https://www.youtube.com/watch?v=rfscVS0vtbw
 */

import dotenv from "dotenv";
dotenv.config();

import {
  extractSubtitles,
  parseSRT,
  searchSubtitles,
  cleanupTempFiles,
} from "./server/tools/srtTool.js";

// ── Configuration ──────────────────────────────────────────────────────────────

// freeCodeCamp - Python for Beginners Full Course (~4.5 hours, auto-captions available)
const YOUTUBE_URL = "https://www.youtube.com/watch?v=rfscVS0vtbw";

// Natural language queries to test (free text - no special syntax required)
const QUERIES = [
  "Where does the instructor explain how to use functions?",
  "What does the instructor say about lists and how to create them?",
  "Where is error handling or try/except explained?",
];

// ── Helpers ────────────────────────────────────────────────────────────────────

function separator(label) {
  const line = "─".repeat(60);
  console.log(`\n${line}`);
  if (label) console.log(`  ${label}`);
  console.log(line);
}

// ── Main ───────────────────────────────────────────────────────────────────────

async function main() {
  console.log("SRT Subtitle Extraction & Natural Language Search Test");
  console.log("=".repeat(60));
  console.log(`Video: ${YOUTUBE_URL}`);

  // ── Step 1: Extract subtitles ────────────────────────────────────────────────
  separator("Step 1: Extracting subtitles via yt-dlp");
  console.log("Downloading subtitles (manual first, then auto-generated fallback)...");

  let rawSrt;
  try {
    rawSrt = await extractSubtitles(YOUTUBE_URL);
    console.log(`✓ Extracted ${rawSrt.length} characters of SRT content`);
    // Show a small preview
    const preview = rawSrt.split("\n").slice(0, 12).join("\n");
    console.log("\nSRT Preview (first 12 lines):");
    console.log(preview);
  } catch (err) {
    console.error(`✗ Extraction failed: ${err.message}`);
    process.exit(1);
  }

  // ── Step 2: Parse SRT ────────────────────────────────────────────────────────
  separator("Step 2: Parsing SRT into subtitle blocks");

  const subtitles = parseSRT(rawSrt);
  console.log(`✓ Parsed ${subtitles.length} subtitle blocks`);

  if (subtitles.length === 0) {
    console.error("✗ No subtitle blocks parsed. The SRT file may be empty or malformed.");
    await cleanupTempFiles();
    process.exit(1);
  }

  // Show first 3 parsed blocks
  console.log("\nFirst 3 parsed blocks:");
  subtitles.slice(0, 3).forEach((s) => {
    console.log(`  [${s.start} → ${s.end}] "${s.text}"`);
  });

  // ── Step 3: Natural language search ─────────────────────────────────────────
  separator("Step 3: Natural language search with Claude");

  for (let i = 0; i < QUERIES.length; i++) {
    const query = QUERIES[i];
    console.log(`\nQuery ${i + 1}: "${query}"`);
    console.log("Searching...");

    try {
      const result = await searchSubtitles(subtitles, query);
      console.log("\nClaude's Answer:");
      console.log(result.answer);
    } catch (err) {
      console.error(`✗ Search failed: ${err.message}`);
    }

    if (i < QUERIES.length - 1) {
      console.log("\n" + "·".repeat(40));
    }
  }

  // ── Cleanup ──────────────────────────────────────────────────────────────────
  separator("Cleanup");
  await cleanupTempFiles();
  console.log("✓ Temporary files removed");

  separator("Done");
  console.log("All tests completed.\n");
}

main().catch((err) => {
  console.error("Unexpected error:", err);
  process.exit(1);
});
