/**
 * Independent local model client for testing Ollama integration
 */

class LocalModelClient {
  constructor(model, baseUrl) {
    this.model = model || process.env.CLAUDE_CODE_LOCAL_MODEL || 'gemma3:4b'
    this.baseUrl = baseUrl || process.env.CLAUDE_CODE_LOCAL_BASE_URL || 'http://localhost:11434'
  }

  async generate(messages, options = {}) {
    const prompt = this.formatPrompt(messages)
    
    const response = await fetch(`${this.baseUrl}/api/generate`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        model: this.model,
        prompt: prompt,
        stream: false, // Disable streaming for simpler handling
        options: {
          temperature: options.temperature || 0.7,
          num_predict: options.max_tokens || 1024,
        },
      }),
    })

    if (!response.ok) {
      throw new Error(`Local model server error: ${response.status} ${response.statusText}`)
    }

    const data = await response.json()
    return {
      content: [{ type: 'text', text: data.response }],
      model: this.model,
      usage: {
        input_tokens: data.prompt_eval_count || 0,
        output_tokens: data.eval_count || 0,
      },
    }
  }

  formatPrompt(messages) {
    let prompt = ''
    
    messages.forEach(msg => {
      const content = typeof msg.content === 'string' ? msg.content : msg.content[0]?.text || ''
      if (msg.role === 'system') {
        prompt += `<system>\n${content}\n</system>\n\n`
      } else if (msg.role === 'user') {
        prompt += `<user>\n${content}\n</user>\n\n`
      } else if (msg.role === 'assistant') {
        prompt += `<assistant>\n${content}\n</assistant>\n\n`
      }
    })
    
    prompt += '<assistant>\n'
    return prompt.trim()
  }
}

module.exports = { LocalModelClient };
