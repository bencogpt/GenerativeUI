#!/usr/bin/env python3
"""
Sentiment Analysis MCP Client Demo

This client demonstrates how to connect to and use the Sentiment Analysis MCP server.
It includes 4 example use cases showing all available tools.

Educational Note:
- This client connects to the MCP server via stdio (standard input/output)
- It spawns the server as a subprocess and communicates via pipes
- Each example shows a real-world use case for the tool
- Error handling demonstrates proper client implementation

Usage:
    python mcp_client.py
"""

import asyncio
import json
from contextlib import AsyncExitStack
from typing import Any, Dict

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


class SentimentAnalysisClient:
    """
    Demo client for the Sentiment Analysis MCP server.

    This client demonstrates best practices for MCP client implementation:
    - Proper connection management with context managers
    - Error handling for network and tool failures
    - Clean output formatting for user display

    Educational Note:
        The AsyncExitStack ensures proper cleanup of async resources,
        even if errors occur during execution.
    """

    def __init__(self):
        """Initialize the client."""
        self.session = None
        self.exit_stack = AsyncExitStack()

    async def connect(self):
        """
        Connect to the MCP server.

        Educational Note:
            We spawn the server as a subprocess. The stdio_client
            handles the communication protocol automatically.
        """
        print("🔌 Connecting to Sentiment Analysis MCP server...")

        # Configure server parameters
        server_params = StdioServerParameters(
            command="python",
            args=["mcp_server.py"],
            env=None  # Inherit environment (includes .env variables)
        )

        # Connect to server
        stdio_transport = await self.exit_stack.enter_async_context(
            stdio_client(server_params)
        )
        self.stdio, self.write = stdio_transport

        # Create session
        self.session = await self.exit_stack.enter_async_context(
            ClientSession(self.stdio, self.write)
        )

        # Initialize session
        await self.session.initialize()

        print("✅ Connected successfully!\n")

    async def list_available_tools(self):
        """
        List all available tools from the server.

        Educational Note:
            This demonstrates the discovery pattern - clients can
            query servers to learn what capabilities they offer.
        """
        print("📋 Available Tools:")
        print("=" * 70)

        response = await self.session.list_tools()

        for i, tool in enumerate(response.tools, 1):
            print(f"\n{i}. {tool.name}")
            print(f"   Description: {tool.description}")

        print("\n" + "=" * 70 + "\n")

    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call a tool on the server.

        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments (must include 'text')

        Returns:
            dict: Tool result

        Educational Note:
            This method wraps the low-level tool call with error handling
            and result parsing, providing a clean interface for users.
        """
        try:
            result = await self.session.call_tool(tool_name, arguments)

            # Parse the result
            if result.content and len(result.content) > 0:
                content = result.content[0]
                if hasattr(content, 'text'):
                    return json.loads(content.text)

            return {"success": False, "error": "Empty response from server"}

        except Exception as e:
            return {
                "success": False,
                "error": f"Tool call failed: {str(e)}"
            }

    def print_result(self, title: str, result: Dict[str, Any]):
        """
        Pretty-print a tool result.

        Args:
            title: Title for the result section
            result: The result dictionary to display

        Educational Note:
            Clean output formatting is important for user experience.
            This method uses emojis and colors (via formatting) to make
            results easy to scan.
        """
        print(f"📊 {title}")
        print("─" * 70)

        if not result.get("success", False):
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
        else:
            # Remove success flag and format nicely
            display_result = {k: v for k, v in result.items() if k != "success"}
            print(json.dumps(display_result, indent=2))

        print()

    async def run_example_1_sentiment(self):
        """
        Example 1: Sentiment Analysis

        Use Case: Analyzing customer reviews to gauge satisfaction
        """
        print("\n" + "=" * 70)
        print("EXAMPLE 1: Sentiment Analysis - Customer Review")
        print("=" * 70)

        text = "I absolutely love this product! It exceeded all my expectations and the customer service was fantastic."

        print(f"\n📝 Input text: {text}\n")

        result = await self.call_tool("analyze_sentiment", {"text": text})
        self.print_result("Sentiment Analysis Result", result)

        # Another example with negative sentiment
        text_negative = "This is the worst purchase I've ever made. Complete waste of money."
        print(f"📝 Input text: {text_negative}\n")

        result = await self.call_tool("analyze_sentiment", {"text": text_negative})
        self.print_result("Sentiment Analysis Result", result)

    async def run_example_2_entities(self):
        """
        Example 2: Named Entity Recognition

        Use Case: Extracting key information from news articles or documents
        """
        print("\n" + "=" * 70)
        print("EXAMPLE 2: Entity Extraction - News Article")
        print("=" * 70)

        text = "Apple Inc. CEO Tim Cook announced new products at an event in Cupertino, California. Microsoft and Google are also competing in this space."

        print(f"\n📝 Input text: {text}\n")

        result = await self.call_tool("extract_entities", {"text": text})
        self.print_result("Named Entity Recognition Result", result)

    async def run_example_3_language(self):
        """
        Example 3: Language Detection

        Use Case: Routing customer support messages to appropriate language teams
        """
        print("\n" + "=" * 70)
        print("EXAMPLE 3: Language Detection - Multi-language Support")
        print("=" * 70)

        # Test multiple languages
        test_texts = [
            ("Hello, how can I help you today?", "English"),
            ("Bonjour, comment puis-je vous aider?", "French"),
            ("Hola, ¿cómo puedo ayudarte hoy?", "Spanish"),
            ("こんにちは、今日はどのようにお手伝いできますか？", "Japanese"),
            ("你好，今天我能帮你什么忙？", "Chinese")
        ]

        for text, expected in test_texts:
            print(f"\n📝 Input text ({expected}): {text}\n")

            result = await self.call_tool("detect_language", {"text": text})
            self.print_result(f"Language Detection Result (Expected: {expected})", result)

    async def run_example_4_emotion(self):
        """
        Example 4: Emotion Classification

        Use Case: Prioritizing customer support tickets based on emotional urgency
        """
        print("\n" + "=" * 70)
        print("EXAMPLE 4: Emotion Classification - Customer Support Ticket")
        print("=" * 70)

        # Different emotional tones
        test_cases = [
            ("I'm so excited about the new features! Can't wait to try them all!", "Joy"),
            ("I'm really frustrated that this keeps breaking. This is the third time!", "Anger"),
            ("I'm worried that I might lose all my data. Is there a backup?", "Fear"),
            ("Thank you so much for your help. I really appreciate it.", "Gratitude/Joy")
        ]

        for text, context in test_cases:
            print(f"\n📝 Input text ({context}): {text}\n")

            result = await self.call_tool("classify_emotion", {"text": text})
            self.print_result(f"Emotion Classification Result (Context: {context})", result)

    async def run_all_examples(self):
        """
        Run all example demonstrations.

        Educational Note:
            This method orchestrates all examples, showing a complete
            workflow from connection to execution to cleanup.
        """
        try:
            # Connect to server
            await self.connect()

            # Show available tools
            await self.list_available_tools()

            # Run all examples
            await self.run_example_1_sentiment()
            await self.run_example_2_entities()
            await self.run_example_3_language()
            await self.run_example_4_emotion()

            print("\n" + "=" * 70)
            print("✨ All examples completed successfully!")
            print("=" * 70)

        except Exception as e:
            print(f"\n❌ Error running examples: {e}")
            raise

        finally:
            # Cleanup
            await self.exit_stack.aclose()
            print("\n🔌 Disconnected from server")

    async def close(self):
        """
        Clean up resources.

        Educational Note:
            Always clean up async resources to prevent leaks.
            The AsyncExitStack handles this automatically, but
            we provide this method for manual cleanup if needed.
        """
        await self.exit_stack.aclose()


async def main():
    """
    Main entry point for the demo client.

    Educational Note:
        This is a complete example of how to use the MCP server.
        Study this code to understand the client-server interaction pattern.
    """
    print("=" * 70)
    print("🚀 Sentiment Analysis MCP Client Demo")
    print("=" * 70)
    print("\nThis demo showcases all 4 tools available in the MCP server:")
    print("  1. Sentiment Analysis - Positive/Negative classification")
    print("  2. Entity Extraction - Named entity recognition")
    print("  3. Language Detection - Identify text language")
    print("  4. Emotion Classification - Detect specific emotions")
    print("\nEach example shows a real-world use case.\n")

    # Create and run client
    client = SentimentAnalysisClient()

    try:
        await client.run_all_examples()
    except KeyboardInterrupt:
        print("\n\n⚠️  Demo interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Demo failed: {e}")
        print("\nTroubleshooting tips:")
        print("  1. Make sure you have a .env file with HF_API_TOKEN")
        print("  2. Check that all dependencies are installed (pip install -r requirements.txt)")
        print("  3. Verify your Hugging Face token is valid")
        print("  4. Make sure mcp_server.py is in the same directory")
    finally:
        await client.close()


if __name__ == "__main__":
    """
    Run the demo when script is executed directly.

    Educational Note:
        The asyncio.run() function is the modern way to run async programs.
        It handles event loop creation, execution, and cleanup automatically.
    """
    asyncio.run(main())
