import express from "express";
import { handleChatRequest } from "../tools/exampleTool.js";

const router = express.Router();

/**
 * POST /chat
 * Handle chat requests and return Claude's response
 */
router.post("/", async (req, res) => {
  try {
    const { message } = req.body;

    if (!message) {
      return res.status(400).json({ error: "Message is required" });
    }

    const response = await handleChatRequest(message);
    res.json({ response });
  } catch (error) {
    console.error("Error in chat route:", error);
    res.status(500).json({
      error: "Failed to process chat request",
      details: error.message
    });
  }
});

export default router;
