import { ChatAnthropic } from "@langchain/anthropic";
import { HumanMessage, SystemMessage } from "@langchain/core/messages";

// Initialize the Claude model via LangChain
const model = new ChatAnthropic({
  modelName: "claude-3-5-sonnet-20241022",
  apiKey: process.env.ANTHROPIC_API_KEY,
  temperature: 0.7,
});

/**
 * Handle chat requests using Claude via LangChain
 * @param {string} userMessage - The user's message
 * @returns {Promise<string>} - Claude's response
 */
export async function handleChatRequest(userMessage) {
  try {
    const messages = [
      new SystemMessage(
        "אתה עוזר AI מועיל שמסייע למשתמשים בעברית. " +
        "כאשר משתמש מבקש ליצור טופס או UI, ענה בפורמט ברור שמציין שיש ליצור אלמנט UI. " +
        "השתמש במילה 'form' בתשובה כאשר יש ליצור טופס."
      ),
      new HumanMessage(userMessage)
    ];

    const response = await model.invoke(messages);
    return response.content;
  } catch (error) {
    console.error("Error calling Claude:", error);
    throw new Error(`Failed to get response from Claude: ${error.message}`);
  }
}

/**
 * Example: Handle a tool call with structured output
 * This demonstrates how to extend the system with custom tools
 */
export async function handleToolRequest(toolName, parameters) {
  const systemPrompt = `אתה עוזר AI עם גישה לכלים. הכלי המבוקש הוא: ${toolName}`;

  const messages = [
    new SystemMessage(systemPrompt),
    new HumanMessage(JSON.stringify(parameters))
  ];

  const response = await model.invoke(messages);
  return {
    tool: toolName,
    result: response.content
  };
}
