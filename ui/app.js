// DOM Elements
const chatOutput = document.getElementById("chat-output");
const chatInput = document.getElementById("chat-input");
const sendBtn = document.getElementById("send-btn");
const adaptiveForm = document.getElementById("adaptive-form");

// State
let isProcessing = false;

/**
 * Add a message to the chat output
 */
function addMessage(content, type = "claude") {
  const messageDiv = document.createElement("div");
  messageDiv.className = `message ${type}-message`;

  if (type === "user") {
    messageDiv.innerHTML = `<strong>את/ה:</strong> ${escapeHtml(content)}`;
  } else if (type === "claude") {
    messageDiv.innerHTML = `<strong>Claude:</strong> ${escapeHtml(content)}`;
  } else if (type === "error") {
    messageDiv.innerHTML = `<strong>שגיאה:</strong> ${escapeHtml(content)}`;
  }

  chatOutput.appendChild(messageDiv);
  chatOutput.scrollTop = chatOutput.scrollHeight;
}

/**
 * Show loading indicator
 */
function showLoading() {
  const loadingDiv = document.createElement("div");
  loadingDiv.className = "message claude-message";
  loadingDiv.id = "loading-indicator";
  loadingDiv.innerHTML = `
    <strong>Claude:</strong> מעבד
    <span class="loading"></span>
    <span class="loading"></span>
    <span class="loading"></span>
  `;
  chatOutput.appendChild(loadingDiv);
  chatOutput.scrollTop = chatOutput.scrollHeight;
}

/**
 * Remove loading indicator
 */
function removeLoading() {
  const loadingDiv = document.getElementById("loading-indicator");
  if (loadingDiv) {
    loadingDiv.remove();
  }
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

/**
 * Check if the response should trigger a form creation
 */
function shouldCreateForm(response) {
  const formKeywords = ["form", "טופס", "הרשמה", "שדה", "input"];
  return formKeywords.some(keyword =>
    response.toLowerCase().includes(keyword)
  );
}

/**
 * Create an adaptive form based on the context
 */
function createAdaptiveForm(context) {
  // Clear previous form
  adaptiveForm.innerHTML = "";

  const formContainer = document.createElement("div");
  formContainer.className = "adaptive-form-container";

  formContainer.innerHTML = `
    <h3>📋 טופס דינמי שנוצר</h3>
    <form id="dynamic-form">
      <input type="text" placeholder="שדה ראשון - שם מלא" required />
      <input type="email" placeholder="שדה שני - אימייל" required />
      <input type="tel" placeholder="שדה שלישי - טלפון" />
      <textarea placeholder="הערות נוספות" rows="3"></textarea>
      <button type="submit">שלח טופס</button>
    </form>
  `;

  adaptiveForm.appendChild(formContainer);

  // Add form submit handler
  const form = document.getElementById("dynamic-form");
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    addMessage("הטופס נשלח בהצלחה! (זוהי הדגמה)", "system");
    adaptiveForm.innerHTML = "";
  });
}

/**
 * Send a chat message
 */
async function sendMessage() {
  const message = chatInput.value.trim();

  if (!message || isProcessing) {
    return;
  }

  // Add user message to chat
  addMessage(message, "user");
  chatInput.value = "";

  // Set processing state
  isProcessing = true;
  sendBtn.disabled = true;
  showLoading();

  try {
    const response = await fetch("/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message })
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    removeLoading();

    if (data.error) {
      addMessage(data.error, "error");
    } else {
      addMessage(data.response, "claude");

      // Check if we should create an adaptive form
      if (shouldCreateForm(data.response)) {
        createAdaptiveForm(data.response);
      }
    }
  } catch (error) {
    removeLoading();
    console.error("Error:", error);
    addMessage(
      `לא ניתן להתחבר לשרת. ודא ש-ANTHROPIC_API_KEY מוגדר ושהשרת פועל.`,
      "error"
    );
  } finally {
    isProcessing = false;
    sendBtn.disabled = false;
    chatInput.focus();
  }
}

// Event Listeners
sendBtn.addEventListener("click", sendMessage);

chatInput.addEventListener("keypress", (e) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

// Focus on input when page loads
chatInput.focus();

// Add some example prompts on first load
setTimeout(() => {
  const examplesDiv = document.createElement("div");
  examplesDiv.className = "message system-message";
  examplesDiv.innerHTML = `
    <strong>דוגמאות לנסות:</strong><br>
    • "צור עבורי טופס להרשמה"<br>
    • "הסבר לי מה זה MCP"<br>
    • "איך אפשר להשתמש ב-LangChain?"
  `;
  chatOutput.appendChild(examplesDiv);
}, 1000);
