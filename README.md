# MCP News Connector

🚀 **MCP connector for fetching news articles from MongoDB** - inspired by OpenAI's Pizza App demo from Dev Day.

This project demonstrates how to build a Model Context Protocol (MCP) server that integrates with ChatGPT's tool-calling feature, enabling natural language queries to fetch news articles from a MongoDB database.

## 📋 Features

- ✅ **MCP-compliant server** built with FastMCP/MCP SDK
- ✅ **MongoDB integration** for real-time news retrieval
- ✅ **Tool-calling architecture** compatible with ChatGPT/OpenAI SDK
- ✅ **Flexible filtering**: by topic, limit, and sort order
- ✅ **Production-ready** with error handling and logging
- ✅ **Well-documented** with inline comments and examples

## 🏗️ Architecture

```
┌─────────────┐
│   ChatGPT   │
│  (OpenAI)   │
└──────┬──────┘
       │ Tool Call: get_news(topic="AI", limit=5)
       ↓
┌─────────────────────────────┐
│   MCP News Connector        │
│   (server.py)               │
│                             │
│  • Validates parameters     │
│  • Queries MongoDB          │
│  • Returns JSON results     │
└──────────┬──────────────────┘
           │
           ↓
    ┌──────────────┐
    │   MongoDB    │
    │  news_db     │
    │   ↳ news_    │
    │     articles │
    └──────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- MongoDB instance (local or Atlas)
- OpenAI API key (for client examples)

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/vikkysarswat/mcp-news-connector.git
cd mcp-news-connector
```

2. **Install dependencies**

```bash
pip install -r requirements.txt
```

3. **Configure environment**

```bash
cp .env.example .env
# Edit .env with your MongoDB URI and OpenAI API key
```

4. **Set up MongoDB** (if using local instance)

```bash
# Start MongoDB
mongod --dbpath /path/to/data

# Import sample data (see "Sample Data" section)
```

### Running the Server

```bash
python server.py
```

You should see:
```
============================================================
MCP News Connector Server
============================================================
Database: news_db
Collection: news_articles

Starting server...

✓ Connected to MongoDB at mongodb://localhost:27017/
```

### Testing with Example Client

```bash
python example_query.py
```

This demonstrates how ChatGPT interacts with the MCP server:

```
======================================================================
USER: Get me the latest AI news
======================================================================

🔧 ChatGPT is calling tools...

Tool: get_news
Arguments: {
  "topic": "AI",
  "limit": 5,
  "sort": "latest"
}

Tool Response Preview:
  - Success: True
  - Count: 5
  - Query: {'topic': 'AI', 'limit': 5, 'sort': 'latest'}

💬 ChatGPT is formulating response...

======================================================================
ASSISTANT:
======================================================================
Here are the latest AI news articles:

1. **OpenAI Releases GPT-5 with Enhanced Reasoning** (TechCrunch)
   OpenAI announces GPT-5 with breakthrough reasoning capabilities...
   Published: October 15, 2025

[... more articles ...]
======================================================================
```

## 📊 Sample MongoDB Data

### Document Structure

Each document in the `news_articles` collection should have:

```json
{
  "_id": ObjectId("..."),
  "title": "OpenAI Releases GPT-5 with Enhanced Reasoning",
  "source": "TechCrunch",
  "summary": "OpenAI announces GPT-5 with breakthrough reasoning capabilities and multimodal understanding.",
  "topic": "AI",
  "published_at": ISODate("2025-10-15T10:30:00Z"),
  "url": "https://techcrunch.com/...",
  "author": "Jane Smith"
}
```

### Import Sample Data

```bash
# Connect to MongoDB
mongo

# Switch to database
use news_db

# Insert sample articles
db.news_articles.insertMany([
  {
    "title": "OpenAI Releases GPT-5 with Enhanced Reasoning",
    "source": "TechCrunch",
    "summary": "OpenAI announces GPT-5 with breakthrough reasoning capabilities.",
    "topic": "AI",
    "published_at": new Date("2025-10-15T10:30:00Z")
  },
  {
    "title": "Stock Market Reaches All-Time High",
    "source": "Bloomberg",
    "summary": "Major indices surge as tech sector leads market rally.",
    "topic": "finance",
    "published_at": new Date("2025-10-14T15:45:00Z")
  },
  {
    "title": "New Quantum Computing Breakthrough Announced",
    "source": "Nature",
    "summary": "Researchers achieve quantum error correction milestone.",
    "topic": "technology",
    "published_at": new Date("2025-10-13T08:20:00Z")
  }
])

# Create index for better query performance
db.news_articles.createIndex({ "topic": 1, "published_at": -1 })
```

## 🛠️ API Reference

### Tool: `get_news`

Fetch news articles from MongoDB with flexible filtering.

**Parameters:**

| Parameter | Type    | Required | Default  | Description                                    |
|-----------|---------|----------|----------|------------------------------------------------|
| `topic`   | string  | No       | `null`   | Filter by topic/category (case-insensitive)   |
| `limit`   | integer | No       | `5`      | Max articles to return (1-50)                  |
| `sort`    | string  | No       | `latest` | Sort order: `"latest"` or `"oldest"`          |

**Returns:**

JSON object with:
```json
{
  "success": true,
  "count": 5,
  "query": {
    "topic": "AI",
    "limit": 5,
    "sort": "latest"
  },
  "articles": [
    {
      "title": "Article Title",
      "source": "News Source",
      "summary": "Brief summary...",
      "published_at": "2025-10-15T10:30:00Z"
    }
  ]
}
```

**Example Queries:**

```python
# User: "Get me the latest AI news"
get_news(topic="AI", limit=5, sort="latest")

# User: "Show 3 finance headlines"
get_news(topic="finance", limit=3, sort="latest")

# User: "I want to see the oldest technology articles"
get_news(topic="technology", limit=10, sort="oldest")
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file with:

```bash
# MongoDB connection
MONGO_URI=mongodb://localhost:27017/
DATABASE_NAME=news_db
COLLECTION_NAME=news_articles

# OpenAI API (for client examples)
OPENAI_API_KEY=sk-your-key-here
```

### MCP Manifest

The `manifest.json` file defines the MCP server capabilities:

```json
{
  "name": "news-connector",
  "description": "MCP connector for fetching news articles from MongoDB",
  "version": "1.0.0",
  "type": "mcp-server",
  "tools": [
    {
      "name": "get_news",
      "description": "Fetch news articles from MongoDB...",
      "inputSchema": { ... }
    }
  ]
}
```

## 🧪 Development

### Project Structure

```
mcp-news-connector/
├── manifest.json          # MCP server definition
├── server.py              # MCP server implementation
├── example_query.py       # ChatGPT SDK client demo
├── requirements.txt       # Python dependencies
├── .env.example           # Environment template
└── README.md              # Documentation
```

### Adding New Features

1. **Add new tool to `server.py`**

```python
@mcp.tool()
def search_news_by_author(author: str) -> str:
    """Search articles by author name"""
    # Implementation
    pass
```

2. **Update `manifest.json`**

```json
{
  "tools": [
    ...,
    {
      "name": "search_news_by_author",
      "description": "...",
      "inputSchema": { ... }
    }
  ]
}
```

3. **Test with example client**

## 🔒 Security Best Practices

- ✅ Never commit `.env` file with secrets
- ✅ Use MongoDB authentication in production
- ✅ Validate and sanitize all user inputs
- ✅ Implement rate limiting for API calls
- ✅ Use TLS/SSL for MongoDB connections
- ✅ Rotate API keys regularly

## 🐛 Troubleshooting

### MongoDB Connection Issues

```bash
# Check if MongoDB is running
mongosh --eval "db.adminCommand('ping')"

# Test connection string
mongosh "mongodb://localhost:27017/news_db"
```

### MCP Server Not Starting

```bash
# Verify dependencies
pip install -r requirements.txt --upgrade

# Check for port conflicts
lsof -i :8000  # or your configured port
```

### Tool Not Being Called

- Verify `manifest.json` is properly formatted
- Check tool description clarity (helps ChatGPT understand when to call)
- Ensure OpenAI API key is valid and has sufficient credits

## 📚 Resources

- [MCP Protocol Specification](https://modelcontextprotocol.io)
- [OpenAI Tool Calling Guide](https://platform.openai.com/docs/guides/function-calling)
- [FastMCP Documentation](https://github.com/jlowin/fastmcp)
- [MongoDB Python Driver](https://pymongo.readthedocs.io/)

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Inspired by OpenAI's Pizza App demo from Dev Day
- Built with [FastMCP](https://github.com/jlowin/fastmcp) framework
- Thanks to the MCP community for protocol development

---

**Questions or Issues?** Open an issue on GitHub or contact the maintainers.

**Star ⭐ this repo** if you find it useful!
