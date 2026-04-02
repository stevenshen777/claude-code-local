#!/bin/bash

# Start simplified Claude Code with local Ollama model

echo "🚀 Starting Simplified Claude Code with local Ollama model..."
echo "📦 Model: ${CLAUDE_CODE_LOCAL_MODEL:-gemma3:4b}"
echo "🌐 Server: ${CLAUDE_CODE_LOCAL_BASE_URL:-http://localhost:11434}"
echo ""

# Set environment variables for local model
export CLAUDE_CODE_USE_LOCAL=true
export CLAUDE_CODE_LOCAL_MODEL=${CLAUDE_CODE_LOCAL_MODEL:-gemma3:4b}
export CLAUDE_CODE_LOCAL_BASE_URL=${CLAUDE_CODE_LOCAL_BASE_URL:-http://localhost:11434}

# Run the simplified CLI
node simple-claude.js
