#!/usr/bin/env python3
"""
MongoDB Setup Script

This script helps you quickly populate your MongoDB database with sample
news articles for testing the MCP News Connector.

Usage:
    python setup_mongodb.py

Requirements:
    - pymongo
    - python-dotenv
"""

import json
import os
from datetime import datetime

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# Load environment variables
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = os.getenv("DATABASE_NAME", "news_db")
COLLECTION_NAME = os.getenv("COLLECTION_NAME", "news_articles")


def setup_database():
    """
    Set up MongoDB database with sample news articles.
    """
    print("="*70)
    print("MongoDB Setup for MCP News Connector")
    print("="*70)
    print(f"\nConnecting to: {MONGO_URI}")
    print(f"Database: {DATABASE_NAME}")
    print(f"Collection: {COLLECTION_NAME}\n")
    
    try:
        # Connect to MongoDB
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        print("✓ Connected to MongoDB\n")
        
        # Get database and collection
        db = client[DATABASE_NAME]
        collection = db[COLLECTION_NAME]
        
        # Check if collection already has data
        existing_count = collection.count_documents({})
        if existing_count > 0:
            print(f"⚠ Collection already contains {existing_count} documents")
            response = input("Do you want to clear existing data? (yes/no): ")
            if response.lower() in ['yes', 'y']:
                collection.delete_many({})
                print("✓ Cleared existing data\n")
            else:
                print("✓ Keeping existing data\n")
        
        # Load sample data
        print("Loading sample data from sample_data.json...")
        with open('sample_data.json', 'r') as f:
            articles = json.load(f)
        
        # Convert ISO date strings to datetime objects
        for article in articles:
            if 'published_at' in article:
                article['published_at'] = datetime.fromisoformat(
                    article['published_at'].replace('Z', '+00:00')
                )
        
        # Insert articles
        result = collection.insert_many(articles)
        print(f"✓ Inserted {len(result.inserted_ids)} articles\n")
        
        # Create indexes for better query performance
        print("Creating indexes...")
        collection.create_index([("topic", 1), ("published_at", -1)])
        collection.create_index([("published_at", -1)])
        print("✓ Created indexes\n")
        
        # Display statistics
        print("="*70)
        print("Database Statistics")
        print("="*70)
        total = collection.count_documents({})
        print(f"Total articles: {total}")
        
        # Count by topic
        pipeline = [
            {"$group": {"_id": "$topic", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        topics = list(collection.aggregate(pipeline))
        print("\nArticles by topic:")
        for topic in topics:
            print(f"  - {topic['_id']}: {topic['count']}")
        
        print("\n" + "="*70)
        print("✓ Setup complete!")
        print("="*70)
        print("\nYou can now run the MCP server:")
        print("  python server.py\n")
        
    except ConnectionFailure:
        print("✗ Failed to connect to MongoDB")
        print("\nPlease ensure:")
        print("  1. MongoDB is running")
        print("  2. MONGO_URI in .env is correct")
        print("  3. Network connectivity is available\n")
    except FileNotFoundError:
        print("✗ sample_data.json not found")
        print("\nPlease ensure sample_data.json is in the same directory\n")
    except Exception as e:
        print(f"✗ Error: {e}\n")


if __name__ == "__main__":
    setup_database()
