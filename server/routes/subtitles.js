import express from "express";
import { extractAndSearch, extractSubtitles, parseSRT, searchSubtitles } from "../tools/srtTool.js";

const router = express.Router();

/**
 * POST /subtitles/search
 * Full pipeline: extract subtitles from a YouTube URL and search with natural language.
 * Body: { youtubeUrl: string, query: string }
 */
router.post("/search", async (req, res) => {
  try {
    const { youtubeUrl, query } = req.body;

    if (!youtubeUrl) {
      return res.status(400).json({ error: "youtubeUrl is required" });
    }
    if (!query) {
      return res.status(400).json({ error: "query is required" });
    }

    const result = await extractAndSearch(youtubeUrl, query);
    res.json(result);
  } catch (error) {
    console.error("Error in subtitles/search route:", error);
    res.status(500).json({
      error: "Failed to extract or search subtitles",
      details: error.message,
    });
  }
});

/**
 * POST /subtitles/parse
 * Parse a raw SRT string without video extraction.
 * Useful for testing the parser with an uploaded/local SRT file.
 * Body: { srtContent: string, query: string }
 */
router.post("/parse", async (req, res) => {
  try {
    const { srtContent, query } = req.body;

    if (!srtContent) {
      return res.status(400).json({ error: "srtContent is required" });
    }

    const subtitles = parseSRT(srtContent);

    if (!query) {
      // Just return parsed blocks without searching
      return res.json({ subtitles, subtitleCount: subtitles.length });
    }

    const result = await searchSubtitles(subtitles, query);
    res.json({ ...result, subtitleCount: subtitles.length });
  } catch (error) {
    console.error("Error in subtitles/parse route:", error);
    res.status(500).json({
      error: "Failed to parse or search subtitles",
      details: error.message,
    });
  }
});

export default router;
