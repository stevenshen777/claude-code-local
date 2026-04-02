#!/usr/bin/env node

/**
 * Test script to verify local model server connection
 */
async function testLocalModel() {
  console.log('Testing local model server connection...')
  
  const localBaseUrl = process.env.CLAUDE_CODE_LOCAL_BASE_URL || 'http://localhost:11434'
  const localModelName = process.env.CLAUDE_CODE_LOCAL_MODEL || 'gemma3:4b'
  
  try {
    // Test connection to Ollama server
    const response = await fetch(`${localBaseUrl}/api/tags`)
    if (!response.ok) {
      throw new Error(`Failed to connect to Ollama server: ${response.status}`)
    }
    
    const models = await response.json()
    console.log('✅ Connected to Ollama server')
    console.log(`Available models:`)
    models.models.forEach(model => {
      console.log(`  - ${model.name}`)
    })
    
    // Test model generation
    console.log(`\nTesting model generation with ${localModelName}...`)
    const generateResponse = await fetch(`${localBaseUrl}/api/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: localModelName,
        prompt: 'Hello, how are you?',
        stream: false,
      }),
    })
    
    if (!generateResponse.ok) {
      throw new Error(`Failed to generate response: ${generateResponse.status}`)
    }
    
    const result = await generateResponse.json()
    console.log('✅ Model generation successful')
    console.log('Response:', result.response.trim())
    
  } catch (error) {
    console.error('❌ Error:', error.message)
    console.log('\nPlease make sure Ollama is running and the model is installed:')
    console.log('  1. Install Ollama: https://ollama.com/download')
    console.log('  2. Pull the model: ollama pull gemma3:4b')
    console.log('  3. Start Ollama server: ollama serve')
    process.exit(1)
  }
}

testLocalModel()
