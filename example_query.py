#!/usr/bin/env python3
"""
ChatGPT SDK Client Example

This script demonstrates how to use the OpenAI SDK to interact with
ChatGPT and call the MCP news connector tool, similar to the Pizza App demo.

Usage:
    python example_query.py

Requirements:
    - openai>=1.3.0
    - python-dotenv
"""

import os
import json
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Define the tool specification (matches manifest.json)
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_news",
            "description": "Fetch news articles from MongoDB based on topic, limit, and sort order",
            "parameters": {
                "type": "object",
                "properties": {
                    "topic": {
                        "type": "string",
                        "description": "Filter articles by topic/category (e.g., 'AI', 'finance', 'technology')"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of articles to return",
                        "default": 5
                    },
                    "sort": {
                        "type": "string",
                        "description": "Sort order: 'latest' for newest first, 'oldest' for oldest first",
                        "enum": ["latest", "oldest"],
                        "default": "latest"
                    }
                },
                "required": []
            }
        }
    }
]


def simulate_get_news(topic: str = None, limit: int = 5, sort: str = "latest") -> str:
    """
    Simulate the get_news tool function.
    
    In production, this would call the actual MCP server running server.py.
    For this demo, we return mock data to show the integration pattern.
    
    Args:
        topic: News topic filter
        limit: Number of articles
        sort: Sort order
        
    Returns:
        JSON string with news articles
    """
    # Mock data (in production, this calls the MCP server)
    mock_articles = [
        {
            "title": "OpenAI Releases GPT-5 with Enhanced Reasoning",
            "source": "TechCrunch",
            "summary": "OpenAI announces GPT-5 with breakthrough reasoning capabilities and multimodal understanding.",
            "published_at": "2025-10-15T10:30:00Z"
        },
        {
            "title": "AI Regulation Framework Approved by EU Parliament",
            "source": "Reuters",
            "summary": "European Union finalizes comprehensive AI regulation framework focusing on safety and transparency.",
            "published_at": "2025-10-14T15:45:00Z"
        },
        {
            "title": "Google DeepMind Achieves Protein Folding Breakthrough",
            "source": "Nature",
            "summary": "AlphaFold 3 demonstrates 99% accuracy in predicting complex protein structures.",
            "published_at": "2025-10-13T08:20:00Z"
        },
        {
            "title": "Microsoft Integrates AI Copilot Across Office Suite",
            "source": "The Verge",
            "summary": "Microsoft expands AI Copilot features to all Office applications with new productivity tools.",
            "published_at": "2025-10-12T14:10:00Z"
        },
        {
            "title": "Startup Raises $200M for AI-Powered Drug Discovery",
            "source": "Bloomberg",
            "summary": "Biotech startup secures major funding to accelerate AI-driven pharmaceutical research.",
            "published_at": "2025-10-11T11:55:00Z"
        }
    ]
    
    # Filter by topic if provided
    if topic:
        filtered = [a for a in mock_articles if topic.lower() in a["title"].lower() or topic.lower() in a["summary"].lower()]
    else:
        filtered = mock_articles
    
    # Apply limit
    filtered = filtered[:limit]
    
    # Sort (mock data already sorted by latest)
    if sort == "oldest":
        filtered = list(reversed(filtered))
    
    return json.dumps({
        "success": True,
        "count": len(filtered),
        "query": {"topic": topic, "limit": limit, "sort": sort},
        "articles": filtered
    }, indent=2)


def run_chat_with_tools(user_message: str) -> None:
    """
    Run a ChatGPT conversation with tool-calling capability.
    
    This demonstrates the Pizza App-style interaction where ChatGPT:
    1. Receives user message
    2. Decides to call the get_news tool
    3. Receives tool results
    4. Formulates natural language response
    
    Args:
        user_message: User's query (e.g., "Get me the latest AI news")
    """
    print("\n" + "="*70)
    print(f"USER: {user_message}")
    print("="*70)
    
    # Initial chat completion request
    messages = [
        {"role": "system", "content": "You are a helpful news assistant. Use the get_news tool to fetch news articles from the database when users ask for news."},
        {"role": "user", "content": user_message}
    ]
    
    response = client.chat.completions.create(
        model="gpt-4-turbo-preview",
        messages=messages,
        tools=TOOLS,
        tool_choice="auto"  # Let ChatGPT decide when to use tools
    )
    
    response_message = response.choices[0].message
    messages.append(response_message)
    
    # Check if ChatGPT wants to call a tool
    if response_message.tool_calls:
        print("\n🔧 ChatGPT is calling tools...\n")
        
        # Process each tool call
        for tool_call in response_message.tool_calls:
            function_name = tool_call.function.name
            function_args = json.loads(tool_call.function.arguments)
            
            print(f"Tool: {function_name}")
            print(f"Arguments: {json.dumps(function_args, indent=2)}")
            
            # Execute the tool (in production, this calls the MCP server)
            if function_name == "get_news":
                tool_response = simulate_get_news(**function_args)
            else:
                tool_response = json.dumps({"error": "Unknown tool"})
            
            print(f"\nTool Response Preview:")
            preview = json.loads(tool_response)
            print(f"  - Success: {preview.get('success')}")
            print(f"  - Count: {preview.get('count')}")
            print(f"  - Query: {preview.get('query')}")
            
            # Add tool response to conversation
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": tool_response
            })
        
        # Get final response from ChatGPT after tool execution
        print("\n💬 ChatGPT is formulating response...\n")
        final_response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=messages
        )
        
        final_message = final_response.choices[0].message.content
    else:
        # No tool call needed
        final_message = response_message.content
    
    print("="*70)
    print("ASSISTANT:")
    print("="*70)
    print(final_message)
    print("="*70 + "\n")


if __name__ == "__main__":
    """
    Example queries demonstrating ChatGPT + MCP tool integration.
    
    These examples show how users naturally ask for news, and ChatGPT
    automatically calls the get_news tool with appropriate parameters.
    """
    
    print("\n" + "#"*70)
    print("#" + " "*20 + "MCP NEWS CONNECTOR DEMO" + " "*20 + "#")
    print("#" + " "*15 + "ChatGPT SDK + Tool Calling Example" + " "*14 + "#")
    print("#"*70)
    
    # Example 1: General news request
    run_chat_with_tools("Get me the latest AI news")
    
    # Example 2: Specific topic with limit
    run_chat_with_tools("Show me 3 technology headlines")
    
    # Example 3: Finance news with sort
    run_chat_with_tools("I want to see the oldest finance articles you have")
    
    print("\n✓ Demo complete!\n")
    print("To run with real MCP server:")
    print("  1. Start server: python server.py")
    print("  2. Configure MCP client to connect to server")
    print("  3. Replace simulate_get_news() with actual MCP call\n")
