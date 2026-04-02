ma#!/usr/bin/env node

/**
 * Simple test script to verify local model integration
 */

async function testLocalModelIntegration() {
  console.log('🧪 Testing local model integration...')
  
  // Set environment variables
  process.env.CLAUDE_CODE_USE_LOCAL = 'true'
  process.env.CLAUDE_CODE_LOCAL_MODEL = 'gemma3:4b'
  process.env.CLAUDE_CODE_LOCAL_BASE_URL = 'http://localhost:11434'
  
  try {
    // Import the local model client functions directly
    const fs = require('fs')
    const path = require('path')
    
    // Read and evaluate the client file
    const clientPath = path.join(__dirname, 'src', 'services', 'api', 'client.ts')
    const clientCode = fs.readFileSync(clientPath, 'utf8')
    
    // Extract the createLocalModelClient function
    const createLocalModelClientMatch = clientCode.match(/function createLocalModelClient\([^}]+\}[^}]+\}/s)
    const formatPromptMatch = clientCode.match(/function formatPrompt\([^}]+\}[^}]+\}/s)
    
    if (!createLocalModelClientMatch || !formatPromptMatch) {
      throw new Error('Could not extract functions from client.ts')
    }
    
    // Create a module context
    const moduleContext = {
      require: require,
      process: process,
      console: console,
      fetch: global.fetch || require('node-fetch'),
    }
    
    // Execute the functions in the context
    const createLocalModelClient = eval(`(function() {
      ${formatPromptMatch[0]}
      ${createLocalModelClientMatch[0]}
      return createLocalModelClient;
    })()`)
    
    // Create a mock request
    const messages = [
      { role: 'system', content: 'You are a helpful AI assistant.' },
      { role: 'user', content: 'Hello, how are you today?' }
    ]
    
    console.log('📡 Creating local model client...')
    const client = createLocalModelClient('gemma3:4b', 3)
    
    console.log('🔧 Testing message generation...')
    const response = await client.messages.create({
      messages,
      temperature: 0.7,
      max_tokens: 1024
    })
    
    console.log('✅ Response received:')
    console.log(response.content[0].text)
    
    console.log('\n🎉 Local model integration test successful!')
    
  } catch (error) {
    console.error('❌ Error:', error.message)
    process.exit(1)
  }
}

testLocalModelIntegration()
