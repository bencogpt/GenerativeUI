# MCP + LangChain (JS) תרגיל עם Claude Code

> **English version below** | [עברית](#hebrew-version)

A comprehensive exercise demonstrating the integration of **MCP (Model Context Protocol)** servers with **LangChain** in JavaScript, featuring **Generative UI** controlled by Claude.

## 🎯 Overview

This project showcases:
- 🤖 **Claude AI** integration via LangChain
- 🛠️ **MCP Server** with Express.js
- 🎨 **Generative UI** - Adaptive forms created by the AI
- 💬 **Real-time Chat** interface
- 🔧 **Tool Management** for extensible functionality

---

## 📁 Project Structure

```
mcp-langchain-exercise/
├── server/
│   ├── index.js              # Main Express server
│   ├── routes/
│   │   └── chat.js           # Chat endpoint handler
│   └── tools/
│       └── exampleTool.js    # LangChain + Claude integration
├── ui/
│   ├── index.html            # Main UI
│   ├── styles.css            # Styling
│   └── app.js                # Client-side logic
├── .env.example              # Environment variables template
├── .gitignore                # Git ignore rules
├── package.json              # Dependencies and scripts
└── README.md                 # This file
```

---

## 🚀 Quick Start

### Prerequisites

- Node.js 18+ installed
- Anthropic API key ([Get one here](https://console.anthropic.com/))

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd GenerativeUI

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### Running the Application

```bash
# Start the server
npm start

# Or use watch mode for development
npm run dev
```

Open your browser and navigate to:
```
http://localhost:3000/index.html
```

---

## 🧪 Testing

### Test the Chat Endpoint

```bash
curl -X POST http://localhost:3000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"Hello, what can you do?"}'
```

### Try These Prompts in the UI

Hebrew:
- "צור עבורי טופס להרשמה"
- "הסבר לי מה זה MCP"
- "איך אפשר להשתמש ב-LangChain?"

English:
- "Create a registration form for me"
- "Explain what MCP is"
- "How can I use LangChain?"

---

## 🔧 Key Features

### 1. **LangChain Integration**

The project uses `@langchain/anthropic` to communicate with Claude:

```javascript
import { ChatAnthropic } from "@langchain/anthropic";

const model = new ChatAnthropic({
  modelName: "claude-3-5-sonnet-20241022",
  apiKey: process.env.ANTHROPIC_API_KEY,
});
```

See: `server/tools/exampleTool.js:1`

### 2. **Generative UI**

The UI automatically detects when Claude suggests creating a form and generates it dynamically:

```javascript
function shouldCreateForm(response) {
  const formKeywords = ["form", "טופס", "הרשמה"];
  return formKeywords.some(keyword =>
    response.toLowerCase().includes(keyword)
  );
}
```

See: `ui/app.js:76`

### 3. **MCP Server Architecture**

Clean separation of concerns:
- **Server**: Express.js handling HTTP requests
- **Routes**: Endpoint definitions
- **Tools**: Business logic and AI integration

---

## 📚 Development Tasks

Extend the project with these enhancements:

1. **Add More MCP Tools**
   - Create new endpoints that return JSON data
   - Implement file operations, database queries, etc.

2. **Intent Recognition**
   - Build a system to detect when to create forms vs. execute tools
   - Use LangChain's function calling capabilities

3. **Conversation Memory**
   - Implement LangChain Memory to maintain context
   - Add conversation history to the UI

4. **Real-time UI Extensions**
   - Add more generative UI components (charts, tables, etc.)
   - Let Claude suggest and create complex UI elements

---

## 🛡️ Security Notes

- Never commit `.env` files with API keys
- Validate and sanitize all user inputs
- Use HTTPS in production
- Implement rate limiting for API calls

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

MIT License - feel free to use this project for learning and development.

---

<a name="hebrew-version"></a>
## גרסה עברית

מדריך זה נועד להרצה ישירה מתוך Claude Code ולספק שלדים להרצה ובדיקה של MCP servers עם LangChain ב־JavaScript.
התרגיל מדגים שילוב בין שרת MCP, ניהול tools, ו־UI גנרטיבי (adaptive forms) שהמודל שולט בו.

### 📦 התקנה והרצה

```bash
# התקן חבילות
npm install

# העתק את קובץ הדוגמה למשתני סביבה
cp .env.example .env

# ערוך את .env והוסף את ה-API key שלך
# ANTHROPIC_API_KEY=your_api_key_here

# הפעל את השרת
npm start
```

### 🌐 פתיחת הממשק

פתח בדפדפן:
```
http://localhost:3000/index.html
```

### 🧪 בדיקת השרת

```bash
curl -X POST http://localhost:3000/chat \
  -H "Content-Type: application/json" \
  -d '{"message":"היי, מה אתה יודע לעשות?"}'
```

### 💡 דוגמאות שימוש

נסה להזין הודעות כמו:
- "צור עבורי טופס להרשמה"
- "הפעל כלי במערכת"
- "הסבר לי מה זה MCP"

צפה כיצד Claude יגיב ביצירת UI אדפטיבי!

### 📝 משימות פיתוח המשך

1. **להוסיף סט של MCP tools** - צור endpoints נוספים שמחזירים נתוני JSON
2. **לבנות מנגנון זיהוי intent** - כדי להחליט מתי ליצור טופס ומתי להפעיל כלי
3. **לבחון שמירת הקשר** - בעזרת LangChain Memory
4. **להוסיף prompt** ב־Claude Code שמציע הרחבות UI בזמן אמת

### 🔑 קבצים חשובים

- `server/index.js` - שרת ראשי
- `server/routes/chat.js` - נתיב ה-chat
- `server/tools/exampleTool.js` - אינטגרציה עם Claude דרך LangChain
- `ui/index.html` - ממשק המשתמש
- `ui/app.js` - לוגיקת הצד לקוח
- `ui/styles.css` - עיצוב

---

## 🙏 תודות

נבנה עם:
- [Claude](https://www.anthropic.com) - מודל ה-AI
- [LangChain](https://js.langchain.com) - framework ל-AI
- [Express.js](https://expressjs.com) - שרת Web
- [Node.js](https://nodejs.org) - סביבת ריצה

---

**Happy Coding! 🚀**
