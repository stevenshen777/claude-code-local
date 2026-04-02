#!/usr/bin/env node

/**
 * Demo script for Claude Code with local models
 */

const { LocalModelClient } = require('./local-model-client.js');

async function demoClaudeCode() {
  console.log('🚀 Claude Code - Local Model Demo');
  console.log('=' .repeat(50));
  
  const client = new LocalModelClient();
  
  const demoQuestions = [
    "Hello! What can you do?",
    "Tell me a short joke about programming",
    "Explain quantum computing in simple terms"
  ];
  
  for (let i = 0; i < demoQuestions.length; i++) {
    const question = demoQuestions[i];
    console.log(`\n🤔 Question ${i + 1}: ${question}`);
    console.log('🤖 Claude is thinking...');
    
    try {
      const messages = [
        { role: 'system', content: 'You are a helpful AI assistant.' },
        { role: 'user', content: question }
      ];
      
      const response = await client.generate(messages);
      console.log(`\n✅ Answer ${i + 1}:`);
      console.log(response.content[0].text);
      
    } catch (error) {
      console.error(`\n❌ Error: ${error.message}`);
      console.log('Please make sure Ollama is running: ollama serve');
      return;
    }
    
    // Add delay between questions
    if (i < demoQuestions.length - 1) {
      console.log('\n' + '=' .repeat(50));
      await new Promise(resolve => setTimeout(resolve, 1000));
    }
  }
  
  console.log('\n🎉 Demo completed!');
  console.log('\nTo start interactive mode:');
  console.log('  ./start-simple.sh');
}

demoClaudeCode();
