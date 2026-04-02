#!/usr/bin/env node

/**
 * Simplified Claude Code interface for local models
 */

const readline = require('readline');
const { LocalModelClient } = require('./local-model-client.js');

class SimpleClaude {
  constructor() {
    this.client = new LocalModelClient();
    this.rl = readline.createInterface({
      input: process.stdin,
      output: process.stdout,
      prompt: 'Claude> '
    });
    
    this.messages = [
      { role: 'system', content: 'You are a helpful AI assistant.' }
    ];
    
    this.welcomeMessage();
  }

  welcomeMessage() {
    console.log('\n🚀 Claude Code - Local Model Edition');
    console.log('📦 Model:', process.env.CLAUDE_CODE_LOCAL_MODEL || 'gemma3:4b');
    console.log('🌐 Server:', process.env.CLAUDE_CODE_LOCAL_BASE_URL || 'http://localhost:11434');
    console.log('💡 Type "exit" to quit, "clear" to clear history\n');
    
    this.startPrompt();
  }

  async handleInput(input) {
    input = input.trim();
    
    if (input.toLowerCase() === 'exit') {
      console.log('\n👋 Goodbye!');
      this.rl.close();
      process.exit(0);
    }
    
    if (input.toLowerCase() === 'clear') {
      this.messages = [this.messages[0]];
      console.log('\n✅ Conversation history cleared');
      this.rl.prompt();
      return;
    }
    
    if (input.toLowerCase() === 'help') {
      this.showHelp();
      return;
    }
    
    try {
      console.log('\n🤖 Thinking...');
      
      this.messages.push({ role: 'user', content: input });
      
      const response = await this.client.generate(this.messages);
      const assistantResponse = response.content[0].text;
      
      this.messages.push({ role: 'assistant', content: assistantResponse });
      
      console.log('\nClaude:', assistantResponse);
      
    } catch (error) {
      console.error('\n❌ Error:', error.message);
      console.log('Please check if Ollama is running: ollama serve');
    }
    
    this.rl.prompt();
  }

  showHelp() {
    console.log('\n📋 Commands:');
    console.log('  exit      - Quit the program');
    console.log('  clear     - Clear conversation history');
    console.log('  help      - Show this help message');
    console.log('  [message] - Send a message to the AI');
    this.rl.prompt();
  }

  startPrompt() {
    this.rl.prompt();
    
    this.rl.on('line', (input) => {
      this.handleInput(input);
    });
    
    this.rl.on('close', () => {
      console.log('\n👋 Goodbye!');
      process.exit(0);
    });
  }
}

// Start the simplified Claude interface
new SimpleClaude();
