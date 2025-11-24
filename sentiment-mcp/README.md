# Sentiment Analysis MCP Server

A production-ready Model Context Protocol (MCP) server for text sentiment and emotion analysis using Hugging Face's state-of-the-art NLP models.

## Overview

This MCP server provides 4 powerful text analysis tools:

1. **Sentiment Analysis** - Classify text as positive or negative
2. **Named Entity Recognition** - Extract people, organizations, and locations
3. **Language Detection** - Identify the language of text
4. **Emotion Classification** - Detect 7 emotions (anger, disgust, fear, joy, neutral, sadness, surprise)

## Project Structure

```
sentiment-mcp/
├── mcp_server.py       # MCP server with 4 tools
├── mcp_client.py       # Demo client with examples
├── hf_helper.py        # Hugging Face API client
├── requirements.txt    # Python dependencies
├── .env.example        # Environment template
└── README.md          # This file
```

## Prerequisites

- Python 3.8 or higher
- Hugging Face account (free)
- API token from Hugging Face

## Quick Start

### 1. Install Dependencies

```bash
# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Set Up Your API Token

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your Hugging Face token
# Get your token from: https://huggingface.co/settings/tokens
```

Your `.env` file should look like:
```
HF_API_TOKEN=hf_your_actual_token_here
```

### 3. Run the Demo Client

```bash
python mcp_client.py
```

This will demonstrate all 4 tools with real examples.

### 4. Start the Server (Standalone)

```bash
python mcp_server.py
```

The server runs in stdio mode and is ready to accept MCP protocol requests.

## Tools Documentation

### 1. analyze_sentiment

Analyzes whether text is positive or negative.

**Use Cases:**
- Customer review analysis
- Social media monitoring
- Feedback categorization
- Brand sentiment tracking

**Example:**
```python
{
    "text": "I absolutely love this product!"
}

# Response:
{
    "success": true,
    "sentiment": "POSITIVE",
    "confidence": 0.9998,
    "text": "I absolutely love this product!"
}
```

**Model:** `distilbert-base-uncased-finetuned-sst-2-english`

---

### 2. extract_entities

Extracts named entities (people, places, organizations) from text.

**Use Cases:**
- Information extraction from documents
- News article analysis
- Resume parsing
- Knowledge graph building

**Example:**
```python
{
    "text": "Apple Inc. CEO Tim Cook announced new products in Cupertino."
}

# Response:
{
    "success": true,
    "entities": [
        {
            "entity": "ORG",
            "word": "Apple Inc.",
            "confidence": 0.9995,
            "start": 0,
            "end": 10
        },
        {
            "entity": "PER",
            "word": "Tim Cook",
            "confidence": 0.9998,
            "start": 15,
            "end": 23
        },
        {
            "entity": "LOC",
            "word": "Cupertino",
            "confidence": 0.9992,
            "start": 54,
            "end": 63
        }
    ],
    "count": 3
}
```

**Entity Types:**
- **PER** - Person (names of people)
- **ORG** - Organization (companies, agencies)
- **LOC** - Location (countries, cities)
- **MISC** - Miscellaneous (events, products)

**Model:** `dslim/bert-base-NER`

---

### 3. detect_language

Identifies the language of input text.

**Use Cases:**
- Multi-language customer support routing
- Content filtering
- Translation pipeline triggers
- Language-specific processing

**Example:**
```python
{
    "text": "Bonjour, comment allez-vous?"
}

# Response:
{
    "success": true,
    "language": "fr",  # French
    "confidence": 0.9999,
    "text": "Bonjour, comment allez-vous?"
}
```

**Supported Languages:** 20+ including:
- English (en), Spanish (es), French (fr), German (de)
- Chinese (zh), Japanese (ja), Arabic (ar), Russian (ru)
- And many more...

**Model:** `papluca/xlm-roberta-base-language-detection`

---

### 4. classify_emotion

Classifies the emotion expressed in text across 7 categories.

**Use Cases:**
- Mental health applications
- Customer support prioritization
- Content recommendation
- User experience research

**Example:**
```python
{
    "text": "I'm so excited about this opportunity!"
}

# Response:
{
    "success": true,
    "primary_emotion": "joy",
    "all_emotions": [
        {"emotion": "joy", "confidence": 0.9856},
        {"emotion": "surprise", "confidence": 0.0089},
        {"emotion": "neutral", "confidence": 0.0034},
        {"emotion": "anger", "confidence": 0.0012},
        {"emotion": "sadness", "confidence": 0.0005},
        {"emotion": "fear", "confidence": 0.0003},
        {"emotion": "disgust", "confidence": 0.0001}
    ]
}
```

**Emotion Categories:**
- **joy** - Happiness, excitement, satisfaction
- **sadness** - Unhappiness, disappointment
- **anger** - Frustration, irritation
- **fear** - Worry, anxiety, concern
- **surprise** - Amazement, shock
- **disgust** - Dislike, revulsion
- **neutral** - No strong emotion

**Model:** `j-hartmann/emotion-english-distilroberta-base`

## Architecture

### System Design

```
┌─────────────┐         ┌─────────────┐         ┌──────────────────┐
│             │  MCP    │             │  HTTP   │                  │
│  AI Client  │◄───────►│ MCP Server  │◄───────►│ Hugging Face API │
│  (Claude)   │Protocol │ (This Proj) │         │  (ML Models)     │
│             │         │             │         │                  │
└─────────────┘         └─────────────┘         └──────────────────┘
```

### Component Overview

1. **MCP Server** (`mcp_server.py`)
   - Implements the MCP protocol
   - Registers 4 tools
   - Handles async requests
   - Routes to appropriate handlers

2. **Hugging Face Client** (`hf_helper.py`)
   - Abstracts HF API calls
   - Handles authentication
   - Provides error handling
   - Formats responses

3. **Demo Client** (`mcp_client.py`)
   - Shows usage examples
   - Demonstrates best practices
   - Tests all 4 tools
   - Educational resource

## Educational Notes

### For First-Year Developers

This project demonstrates several important concepts:

#### 1. API Design Patterns

- **Client Pattern**: `HuggingFaceClient` encapsulates API logic
- **Facade Pattern**: Simple interface to complex ML models
- **Error Handling**: Graceful degradation and user-friendly messages

#### 2. Async Programming

```python
async def analyze_sentiment(self, text: str):
    # Run sync code in thread pool
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, self.hf_client.analyze_sentiment, text)
    return result
```

**Why async?**
- Non-blocking I/O for better performance
- Handle multiple requests concurrently
- Standard for modern Python servers

#### 3. Security Best Practices

- Environment variables for secrets
- No hardcoded tokens
- `.env` files excluded from git
- Token rotation recommendations

#### 4. Code Organization

- Separation of concerns (client, server, helper)
- Clear module boundaries
- Comprehensive documentation
- Type hints for clarity

#### 5. Error Handling

```python
try:
    result = self.query_model(model_name, text)
except requests.exceptions.Timeout:
    raise ValueError("Request timed out. Model might be loading.")
except requests.exceptions.RequestException as e:
    raise ValueError(f"API request failed: {str(e)}")
```

**Principles:**
- Catch specific exceptions
- Provide helpful error messages
- Log for debugging
- Never expose sensitive data in errors

## Advanced Usage

### Integrating with Claude Desktop

Add to your MCP settings file:

**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "sentiment-analysis": {
      "command": "python",
      "args": ["/path/to/sentiment-mcp/mcp_server.py"],
      "env": {
        "HF_API_TOKEN": "your_token_here"
      }
    }
  }
}
```

### Using in Your Own Code

```python
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def analyze_text(text):
    server_params = StdioServerParameters(
        command="python",
        args=["mcp_server.py"]
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool(
                "analyze_sentiment",
                {"text": text}
            )

            return result
```

### Standalone Python Usage

You can also use the Hugging Face client directly without MCP:

```python
from hf_helper import HuggingFaceClient

client = HuggingFaceClient()

# Sentiment analysis
sentiment = client.analyze_sentiment("Great product!")
print(sentiment)

# Entity extraction
entities = client.extract_entities("Steve Jobs founded Apple.")
print(entities)

# Language detection
language = client.detect_language("Hola amigo")
print(language)

# Emotion classification
emotions = client.classify_emotion("I'm so happy!")
print(emotions)
```

## Troubleshooting

### "HF_API_TOKEN not found"

**Solution:** Create a `.env` file with your token:
```bash
cp .env.example .env
# Edit .env and add your token
```

### "Request timed out"

**Cause:** Models need to "warm up" on first use.

**Solution:** Wait 30 seconds and retry. Subsequent requests will be faster.

### "Model is currently loading"

**Cause:** Free-tier models sleep when inactive.

**Solution:** Wait 1-2 minutes for the model to load, then retry.

### Import errors

**Solution:** Make sure you're in the correct directory and have installed dependencies:
```bash
cd sentiment-mcp
pip install -r requirements.txt
```

### Rate limiting

**Cause:** Too many requests to Hugging Face API.

**Solution:**
- Use a Hugging Face Pro account for higher limits
- Implement caching for repeated queries
- Add delays between requests

## Performance Considerations

### Response Times

- **First request**: 5-30 seconds (model loading)
- **Subsequent requests**: 1-3 seconds
- **With HF Pro**: Sub-second responses

### Rate Limits

**Free tier:**
- 30 requests per minute per model
- Models sleep after 15 minutes of inactivity

**Pro tier ($9/month):**
- Unlimited requests
- Faster inference
- Models stay loaded

### Optimization Tips

1. **Cache results** for repeated queries
2. **Batch requests** when possible
3. **Use HF Pro** for production
4. **Consider self-hosting** models for high volume

## Testing

Run the test client:
```bash
python mcp_client.py
```

Test individual tools:
```bash
python hf_helper.py
```

## Production Deployment

### Checklist

- [ ] Pin exact dependency versions in requirements.txt
- [ ] Set up monitoring and logging
- [ ] Implement rate limiting
- [ ] Add caching layer (Redis)
- [ ] Use environment variables for configuration
- [ ] Set up error tracking (Sentry)
- [ ] Implement health checks
- [ ] Add request timeouts
- [ ] Use HF Pro account
- [ ] Set up CI/CD pipeline

### Scaling Considerations

For high-volume production use:

1. **Self-host models** using Hugging Face Inference Endpoints
2. **Load balancing** across multiple instances
3. **Caching** with Redis or similar
4. **Request queuing** for traffic spikes
5. **Monitoring** with Prometheus/Grafana

## Contributing

Suggestions for improvement:

1. Add more NLP tools (summarization, translation, Q&A)
2. Implement caching layer
3. Add batch processing support
4. Create web UI for testing
5. Add more comprehensive tests
6. Support for other model providers

## Resources

### Documentation

- [MCP Documentation](https://modelcontextprotocol.io/)
- [Hugging Face Inference API](https://huggingface.co/docs/api-inference/)
- [Python asyncio Guide](https://docs.python.org/3/library/asyncio.html)

### Model Cards

- [Sentiment Model](https://huggingface.co/distilbert-base-uncased-finetuned-sst-2-english)
- [NER Model](https://huggingface.co/dslim/bert-base-NER)
- [Language Detection](https://huggingface.co/papluca/xlm-roberta-base-language-detection)
- [Emotion Model](https://huggingface.co/j-hartmann/emotion-english-distilroberta-base)

### Getting Help

- Hugging Face Forums: https://discuss.huggingface.co/
- MCP Discord: https://discord.gg/mcp
- Python Discord: https://discord.gg/python

## License

This project is provided as-is for educational purposes. The Hugging Face models used have their own licenses - please check each model card for details.

## Acknowledgments

- **Hugging Face** for providing free ML model inference
- **Anthropic** for the MCP protocol
- **Model authors** for their excellent NLP models

---

## Summary

You now have a complete, production-ready MCP server for text analysis! This project demonstrates:

- Modern Python async programming
- MCP protocol implementation
- API integration best practices
- Security and error handling
- Clean code architecture
- Comprehensive documentation

**Next Steps:**
1. Run the demo: `python mcp_client.py`
2. Integrate with Claude Desktop
3. Build your own tools using this as a template
4. Explore other Hugging Face models

Happy coding! 🚀
