#!/usr/bin/env python3
"""
MCP News Connector Server

This MCP server provides a tool-calling interface for fetching news articles
from a MongoDB database. It's designed to work with ChatGPT's tool-calling
feature, similar to the OpenAI Pizza App demo.

Usage:
    python server.py

Requirements:
    - Python 3.8+
    - FastMCP or MCP SDK
    - pymongo
    - python-dotenv
"""

import os
import json
from datetime import datetime
from typing import Optional, List, Dict, Any

from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, OperationFailure

# FastMCP provides a simple way to create MCP servers
try:
    from mcp.server.fastmcp import FastMCP
except ImportError:
    # Fallback to standard MCP SDK if FastMCP not available
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent

# Load environment variables from .env file
load_dotenv()

# MongoDB configuration from environment
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = os.getenv("DATABASE_NAME", "news_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "news_articles")

# Global MongoDB client (initialized on first use)
_mongo_client: Optional[MongoClient] = None


def get_mongo_client() -> MongoClient:
    """
    Get or create MongoDB client connection.
    
    Returns:
        MongoClient: Connected MongoDB client instance
        
    Raises:
        ConnectionFailure: If unable to connect to MongoDB
    """
    global _mongo_client
    
    if _mongo_client is None:
        try:
            _mongo_client = MongoClient(
                MONGO_URI,
                serverSelectionTimeoutMS=5000,  # 5 second timeout
                connectTimeoutMS=5000
            )
            # Verify connection
            _mongo_client.admin.command('ping')
            print(f"✓ Connected to MongoDB at {MONGO_URI}")
        except ConnectionFailure as e:
            print(f"✗ Failed to connect to MongoDB: {e}")
            raise
    
    return _mongo_client


def fetch_news_from_mongodb(
    topic: Optional[str] = None,
    limit: int = 5,
    sort: str = "latest"
) -> List[Dict[str, Any]]:
    """
    Fetch news articles from MongoDB based on filters.
    
    Args:
        topic: Optional topic/category filter (e.g., 'AI', 'finance')
        limit: Maximum number of articles to return (default: 5)
        sort: Sort order - 'latest' or 'oldest' (default: 'latest')
        
    Returns:
        List of news article dictionaries with keys:
        - title: Article headline
        - source: News source
        - summary: Brief summary
        - published_at: Publication timestamp (ISO format)
        
    Example MongoDB query:
        db.news_articles.find(
            {"topic": "AI"},
            {"_id": 0, "title": 1, "source": 1, "summary": 1, "published_at": 1}
        ).sort("published_at", -1).limit(5)
    """
    try:
        # Get database and collection
        client = get_mongo_client()
        db = client[DATABASE_NAME]
        collection = db[COLLECTION_NAME]
        
        # Build query filter
        query_filter = {}
        if topic:
            # Case-insensitive topic match
            query_filter["topic"] = {"$regex": topic, "$options": "i"}
        
        # Determine sort order
        sort_direction = DESCENDING if sort == "latest" else ASCENDING
        
        # Project only required fields (exclude MongoDB _id)
        projection = {
            "_id": 0,
            "title": 1,
            "source": 1,
            "summary": 1,
            "published_at": 1
        }
        
        # Execute query
        cursor = collection.find(
            query_filter,
            projection
        ).sort("published_at", sort_direction).limit(limit)
        
        # Convert cursor to list and format dates
        articles = []
        for doc in cursor:
            # Ensure published_at is in ISO format string
            if isinstance(doc.get("published_at"), datetime):
                doc["published_at"] = doc["published_at"].isoformat()
            articles.append(doc)
        
        print(f"✓ Found {len(articles)} articles (topic={topic}, limit={limit}, sort={sort})")
        return articles
        
    except OperationFailure as e:
        print(f"✗ MongoDB operation failed: {e}")
        return []
    except Exception as e:
        print(f"✗ Error fetching news: {e}")
        return []


# Initialize FastMCP server
mcp = FastMCP("News Connector")


@mcp.tool()
def get_news(
    topic: Optional[str] = None,
    limit: int = 5,
    sort: str = "latest"
) -> str:
    """
    Fetch news articles from MongoDB database.
    
    This tool queries a MongoDB collection for news articles and returns
    them in a structured JSON format. It supports filtering by topic,
    limiting results, and sorting by publication date.
    
    Args:
        topic: Filter articles by topic/category (optional)
               Examples: 'AI', 'finance', 'technology', 'sports'
        limit: Maximum number of articles to return (1-50, default: 5)
        sort: Sort order - 'latest' for newest first, 'oldest' for oldest first
              (default: 'latest')
    
    Returns:
        JSON string containing list of news articles, each with:
        - title: Article headline
        - source: News source/publication
        - summary: Brief article summary
        - published_at: Publication timestamp in ISO 8601 format
        
    Example:
        User: "Get me the latest AI news"
        Tool call: get_news(topic="AI", limit=5, sort="latest")
        
        User: "Show 3 finance headlines from oldest to newest"
        Tool call: get_news(topic="finance", limit=3, sort="oldest")
    """
    # Validate limit parameter
    limit = max(1, min(50, limit))  # Clamp between 1 and 50
    
    # Validate sort parameter
    if sort not in ["latest", "oldest"]:
        sort = "latest"
    
    # Fetch articles from MongoDB
    articles = fetch_news_from_mongodb(topic=topic, limit=limit, sort=sort)
    
    # Return as JSON string (ChatGPT will parse this)
    return json.dumps({
        "success": True,
        "count": len(articles),
        "query": {
            "topic": topic,
            "limit": limit,
            "sort": sort
        },
        "articles": articles
    }, indent=2)


if __name__ == "__main__":
    """
    Run the MCP server.
    
    The server will start and listen for tool calls from ChatGPT or any
    MCP-compliant client. It communicates via stdio (standard input/output).
    """
    print("="*60)
    print("MCP News Connector Server")
    print("="*60)
    print(f"Database: {DATABASE_NAME}")
    print(f"Collection: {COLLECTION_NAME}")
    print("\nStarting server...\n")
    
    # Run the FastMCP server
    mcp.run()
