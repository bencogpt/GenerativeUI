import { ChatAnthropic } from "@langchain/anthropic";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
import { readFile, readdir, rm, mkdir } from "node:fs/promises";
import { existsSync } from "node:fs";
import path from "node:path";
import os from "node:os";

const execFileAsync = promisify(execFile);

const model = new ChatAnthropic({
  modelName: "claude-3-5-sonnet-20241022",
  apiKey: process.env.ANTHROPIC_API_KEY,
  temperature: 0,
});

const TMP_DIR = path.join(os.tmpdir(), "srt-extract");

/**
 * Extract subtitles from a YouTube video using yt-dlp.
 * Tries manual captions first, falls back to auto-generated.
 * @param {string} youtubeUrl
 * @returns {Promise<string>} Raw SRT file content
 */
export async function extractSubtitles(youtubeUrl) {
  await mkdir(TMP_DIR, { recursive: true });

  const outputTemplate = path.join(TMP_DIR, "%(id)s.%(ext)s");

  // Try manual captions first
  try {
    await execFileAsync("yt-dlp", [
      "--write-subs",
      "--sub-lang", "en",
      "--sub-format", "srt",
      "--skip-download",
      "--output", outputTemplate,
      youtubeUrl,
    ]);
  } catch {
    // Ignore errors from first attempt
  }

  let srtFile = await findSrtFile(TMP_DIR);

  // Fall back to auto-generated captions
  if (!srtFile) {
    try {
      await execFileAsync("yt-dlp", [
        "--write-auto-sub",
        "--sub-lang", "en",
        "--sub-format", "srt",
        "--skip-download",
        "--output", outputTemplate,
        youtubeUrl,
      ]);
    } catch (err) {
      throw new Error(`yt-dlp failed: ${err.message}. Ensure yt-dlp is installed (pip install yt-dlp).`);
    }
    srtFile = await findSrtFile(TMP_DIR);
  }

  if (!srtFile) {
    throw new Error("No English subtitles found for this video (tried manual and auto-generated).");
  }

  const content = await readFile(srtFile, "utf-8");
  return content;
}

async function findSrtFile(dir) {
  if (!existsSync(dir)) return null;
  const files = await readdir(dir);
  const srt = files.find((f) => f.endsWith(".srt") || f.includes(".en."));
  return srt ? path.join(dir, srt) : null;
}

/**
 * Clean up the temporary extraction directory.
 */
export async function cleanupTempFiles() {
  if (existsSync(TMP_DIR)) {
    await rm(TMP_DIR, { recursive: true, force: true });
  }
}

/**
 * Parse raw SRT content into structured subtitle blocks.
 * @param {string} srtContent
 * @returns {Array<{ index: number, start: string, end: string, text: string }>}
 */
export function parseSRT(srtContent) {
  // Normalize line endings and split into blocks
  const blocks = srtContent.replace(/\r\n/g, "\n").trim().split(/\n\n+/);

  const subtitles = [];
  for (const block of blocks) {
    const lines = block.trim().split("\n");
    if (lines.length < 3) continue;

    const indexLine = lines[0].trim();
    const timingLine = lines[1].trim();
    const textLines = lines.slice(2);

    const timingMatch = timingLine.match(
      /^(\d{2}:\d{2}:\d{2}[,.]\d{3})\s*-->\s*(\d{2}:\d{2}:\d{2}[,.]\d{3})/
    );
    if (!timingMatch) continue;

    const rawText = textLines
      .join(" ")
      .replace(/<[^>]+>/g, "")   // strip HTML tags (e.g. <i>, <b>)
      .replace(/\{[^}]+\}/g, "") // strip style blocks
      .trim();

    if (!rawText) continue;

    subtitles.push({
      index: parseInt(indexLine, 10) || subtitles.length + 1,
      start: timingMatch[1].replace(",", "."),
      end: timingMatch[2].replace(",", "."),
      text: rawText,
    });
  }
  return subtitles;
}

/**
 * Format parsed subtitles as compact plain text for Claude.
 * Truncates to 500 blocks to stay within context limits.
 * @param {Array} subtitles
 * @returns {string}
 */
function formatSubtitlesForClaude(subtitles) {
  const MAX_BLOCKS = 500;
  const slice = subtitles.slice(0, MAX_BLOCKS);
  return slice.map((s) => `[${s.start}] ${s.text}`).join("\n");
}

/**
 * Search subtitle content using natural language via Claude.
 * @param {Array} subtitles - Parsed subtitle blocks
 * @param {string} query - Natural language search query
 * @returns {Promise<{ answer: string, matches: Array }>}
 */
export async function searchSubtitles(subtitles, query) {
  const formattedSubtitles = formatSubtitlesForClaude(subtitles);

  const messages = [
    new SystemMessage(
      "You are a subtitle search assistant. You receive SRT subtitle data from a tutorial video " +
      "and a user query. Your job is to:\n" +
      "1. Find the most relevant subtitle segments that answer the query\n" +
      "2. Return a concise answer with the exact timestamps where the topic is discussed\n" +
      "3. Quote 1-3 relevant subtitle lines verbatim\n" +
      "Format: start with a direct answer, then list matching timestamps with quoted text."
    ),
    new HumanMessage(
      `SUBTITLES:\n${formattedSubtitles}\n\nQUERY: ${query}`
    ),
  ];

  try {
    const response = await model.invoke(messages);
    return {
      answer: response.content,
      totalBlocks: subtitles.length,
      query,
    };
  } catch (error) {
    throw new Error(`Claude search failed: ${error.message}`);
  }
}

/**
 * Full pipeline: extract → parse → search, with optional cleanup.
 * @param {string} youtubeUrl
 * @param {string} query
 * @param {boolean} cleanup - Remove temp files after extraction (default: true)
 */
export async function extractAndSearch(youtubeUrl, query, cleanup = true) {
  try {
    const rawSrt = await extractSubtitles(youtubeUrl);
    const subtitles = parseSRT(rawSrt);

    if (subtitles.length === 0) {
      throw new Error("SRT file was downloaded but could not be parsed into subtitle blocks.");
    }

    const result = await searchSubtitles(subtitles, query);
    return { ...result, subtitleCount: subtitles.length };
  } finally {
    if (cleanup) await cleanupTempFiles();
  }
}
