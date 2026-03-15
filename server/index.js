import express from "express";
import dotenv from "dotenv";
import path from "path";
import { fileURLToPath } from "url";

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
app.use(express.json());

// Serve static UI files
app.use(express.static(path.join(__dirname, "../ui")));

// Import and use chat route
import chatRoute from "./routes/chat.js";
app.use("/chat", chatRoute);

// Import and use subtitles route
import subtitlesRoute from "./routes/subtitles.js";
app.use("/subtitles", subtitlesRoute);

const PORT = process.env.PORT || 3000;

app.listen(PORT, () => {
  console.log(`🚀 MCP Server running at http://localhost:${PORT}`);
  console.log(`📱 UI available at http://localhost:${PORT}/index.html`);
});
