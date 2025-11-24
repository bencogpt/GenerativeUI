#!/usr/bin/env python3
"""
Sentiment Analysis MCP Server

This MCP server provides text analysis tools using Hugging Face models.
It exposes 4 tools for analyzing text: sentiment, entities, language, and emotion.

Educational Note:
- MCP (Model Context Protocol) is a protocol for AI tool integration
- This server runs in stdio mode, communicating via standard input/output
- The server is async, allowing it to handle multiple requests efficiently
- Each tool is a separate function that can be called by MCP clients

Architecture:
    Client (AI) <-> MCP Protocol <-> This Server <-> Hugging Face API
"""

import asyncio
import json
import logging
from typing import Any, Dict, List

# MCP SDK imports
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Our Hugging Face helper
from hf_helper import HuggingFaceClient

# Configure logging for debugging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("sentiment-mcp-server")


class SentimentMCPServer:
    """
    MCP Server for text sentiment and emotion analysis.

    This class encapsulates the MCP server and all tool implementations.
    It initializes the Hugging Face client and registers all available tools.

    Educational Note:
        This is a good example of the "facade pattern" - providing a simple
        interface to a complex subsystem (in this case, multiple ML models).
    """

    def __init__(self):
        """Initialize the MCP server and Hugging Face client."""
        self.server = Server("sentiment-analysis-server")
        self.hf_client = None  # Will be initialized when server starts

        logger.info("Sentiment MCP Server initialized")

    async def initialize_hf_client(self):
        """
        Initialize the Hugging Face client.

        Educational Note:
            We initialize the client here (not in __init__) because
            we want to handle any errors during server startup, and
            potentially perform async initialization in the future.
        """
        try:
            self.hf_client = HuggingFaceClient()
            logger.info("Hugging Face client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Hugging Face client: {e}")
            raise

    # Tool 1: Sentiment Analysis
    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze the sentiment (positive/negative) of input text.

        Args:
            text: The text to analyze

        Returns:
            dict: Sentiment label and confidence score

        Educational Note:
            This is an async function, allowing the server to handle
            other requests while waiting for the API response.
        """
        try:
            # Run the synchronous HF API call in a thread pool
            # to avoid blocking the async event loop
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.hf_client.analyze_sentiment,
                text
            )

            logger.info(f"Sentiment analysis completed: {result['label']}")
            return {
                "success": True,
                "sentiment": result['label'],
                "confidence": round(result['score'], 4),
                "text": text
            }

        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    # Tool 2: Named Entity Recognition
    async def extract_entities(self, text: str) -> Dict[str, Any]:
        """
        Extract named entities (people, places, organizations) from text.

        Args:
            text: The text to analyze

        Returns:
            dict: List of entities with their types and positions

        Educational Note:
            NER is useful for information extraction tasks like
            building knowledge graphs or summarizing documents.
        """
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.hf_client.extract_entities,
                text
            )

            # Format entities for better readability
            entities = [
                {
                    "entity": ent.get('entity_group', ent.get('entity')),
                    "word": ent['word'],
                    "confidence": round(ent['score'], 4),
                    "start": ent['start'],
                    "end": ent['end']
                }
                for ent in result
            ]

            logger.info(f"Extracted {len(entities)} entities")
            return {
                "success": True,
                "entities": entities,
                "count": len(entities),
                "text": text
            }

        except Exception as e:
            logger.error(f"Entity extraction error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    # Tool 3: Language Detection
    async def detect_language(self, text: str) -> Dict[str, Any]:
        """
        Detect the language of the input text.

        Args:
            text: The text to analyze

        Returns:
            dict: Language code and confidence score

        Educational Note:
            Language detection uses statistical models to identify
            the language based on character patterns and n-grams.
        """
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.hf_client.detect_language,
                text
            )

            logger.info(f"Language detected: {result['label']}")
            return {
                "success": True,
                "language": result['label'],
                "confidence": round(result['score'], 4),
                "text": text
            }

        except Exception as e:
            logger.error(f"Language detection error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    # Tool 4: Emotion Classification
    async def classify_emotion(self, text: str) -> Dict[str, Any]:
        """
        Classify the emotion expressed in the text.

        Args:
            text: The text to analyze

        Returns:
            dict: All emotion scores (anger, disgust, fear, joy, neutral, sadness, surprise)

        Educational Note:
            Emotion classification is a multi-label problem where text
            can express multiple emotions simultaneously. The model
            returns scores for each emotion category.
        """
        try:
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.hf_client.classify_emotion,
                text
            )

            # Sort emotions by score (highest first)
            emotions = sorted(
                [
                    {
                        "emotion": em['label'],
                        "confidence": round(em['score'], 4)
                    }
                    for em in result
                ],
                key=lambda x: x['confidence'],
                reverse=True
            )

            primary_emotion = emotions[0]['emotion'] if emotions else "unknown"
            logger.info(f"Primary emotion detected: {primary_emotion}")

            return {
                "success": True,
                "primary_emotion": primary_emotion,
                "all_emotions": emotions,
                "text": text
            }

        except Exception as e:
            logger.error(f"Emotion classification error: {e}")
            return {
                "success": False,
                "error": str(e)
            }

    def register_tools(self):
        """
        Register all available tools with the MCP server.

        Educational Note:
            This pattern separates tool registration from implementation,
            making it easy to add or remove tools. The Tool schema defines
            what parameters each tool accepts.
        """

        # Register tool handlers
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """
            Return the list of available tools.

            Educational Note:
                This decorator pattern is used by the MCP SDK to
                register handlers for different protocol methods.
            """
            return [
                Tool(
                    name="analyze_sentiment",
                    description=(
                        "Analyzes the sentiment of text and returns whether it's "
                        "positive or negative with a confidence score. "
                        "Use this to understand the emotional tone of customer feedback, "
                        "reviews, social media posts, or any text content."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to analyze for sentiment"
                            }
                        },
                        "required": ["text"]
                    }
                ),
                Tool(
                    name="extract_entities",
                    description=(
                        "Extracts named entities from text, including people (PER), "
                        "organizations (ORG), locations (LOC), and miscellaneous entities (MISC). "
                        "Use this to identify key entities in documents, articles, or messages."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to extract entities from"
                            }
                        },
                        "required": ["text"]
                    }
                ),
                Tool(
                    name="detect_language",
                    description=(
                        "Detects the language of the input text with a confidence score. "
                        "Supports 20+ languages including English, Spanish, French, German, "
                        "Chinese, Japanese, and more. Use this to route multilingual content "
                        "or filter by language."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to detect the language of"
                            }
                        },
                        "required": ["text"]
                    }
                ),
                Tool(
                    name="classify_emotion",
                    description=(
                        "Classifies the emotion expressed in text across 7 categories: "
                        "anger, disgust, fear, joy, neutral, sadness, and surprise. "
                        "Returns all emotion scores to capture nuanced emotional content. "
                        "Use this for mental health apps, customer service prioritization, "
                        "or content analysis."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "text": {
                                "type": "string",
                                "description": "The text to classify emotions for"
                            }
                        },
                        "required": ["text"]
                    }
                )
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: Any) -> List[TextContent]:
            """
            Handle tool execution requests.

            Args:
                name: Name of the tool to execute
                arguments: Tool arguments (must include 'text' parameter)

            Returns:
                List of TextContent with the tool results

            Educational Note:
                This is the main entry point for tool execution.
                It routes requests to the appropriate handler based on tool name.
            """
            logger.info(f"Tool called: {name}")

            # Validate input
            if not isinstance(arguments, dict) or "text" not in arguments:
                error_result = {
                    "success": False,
                    "error": "Missing required 'text' parameter"
                }
                return [TextContent(type="text", text=json.dumps(error_result, indent=2))]

            text = arguments["text"]

            # Route to appropriate tool
            if name == "analyze_sentiment":
                result = await self.analyze_sentiment(text)
            elif name == "extract_entities":
                result = await self.extract_entities(text)
            elif name == "detect_language":
                result = await self.detect_language(text)
            elif name == "classify_emotion":
                result = await self.classify_emotion(text)
            else:
                result = {
                    "success": False,
                    "error": f"Unknown tool: {name}"
                }

            # Return formatted result
            return [TextContent(
                type="text",
                text=json.dumps(result, indent=2)
            )]

    async def run(self):
        """
        Start the MCP server with stdio transport.

        Educational Note:
            stdio transport means the server communicates via standard
            input/output, making it easy to integrate with various clients.
            The server runs indefinitely until interrupted.
        """
        # Initialize HF client
        await self.initialize_hf_client()

        # Register all tools
        self.register_tools()

        logger.info("Starting MCP server with stdio transport...")
        logger.info("Server is ready to accept requests")

        # Run the server
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )


async def main():
    """
    Main entry point for the server.

    Educational Note:
        This function creates and starts the server.
        Error handling ensures graceful shutdown on failures.
    """
    try:
        server = SentimentMCPServer()
        await server.run()
    except KeyboardInterrupt:
        logger.info("Server interrupted by user")
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    """
    Entry point when script is run directly.

    Educational Note:
        asyncio.run() creates an event loop, runs the coroutine,
        and handles cleanup. This is the standard way to run
        async programs in Python.
    """
    asyncio.run(main())
