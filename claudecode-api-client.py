#!/usr/bin/env python3
"""
Claude Code API Client
远程访问Claude Code API服务器
"""

import argparse
import json
import requests
import sys
import readline
import time

class ClaudeCodeAPIClient:
    def __init__(self, server_url="http://localhost:11444"):
        self.server_url = server_url
    
    def get_status(self):
        """获取服务器状态"""
        try:
            response = requests.get(f"{self.server_url}/api/status")
            if response.status_code == 200:
                return response.json()
            else:
                return {'status': 'error', 'message': f'HTTP Error {response.status_code}'}
        except requests.exceptions.RequestException as e:
            return {'status': 'error', 'message': f'Connection error: {str(e)}'}
    
    def get_models(self):
        """获取可用模型列表"""
        try:
            response = requests.get(f"{self.server_url}/api/models")
            if response.status_code == 200:
                return response.json()
            else:
                return {'status': 'error', 'message': f'HTTP Error {response.status_code}'}
        except requests.exceptions.RequestException as e:
            return {'status': 'error', 'message': f'Connection error: {str(e)}'}
    
    def get_resources(self):
        """获取系统资源信息"""
        try:
            response = requests.get(f"{self.server_url}/api/resources")
            if response.status_code == 200:
                return response.json()
            else:
                return {'status': 'error', 'message': f'HTTP Error {response.status_code}'}
        except requests.exceptions.RequestException as e:
            return {'status': 'error', 'message': f'Connection error: {str(e)}'}
    
    def load_model(self, model_name):
        """加载模型"""
        try:
            response = requests.post(
                f"{self.server_url}/api/load_model",
                json={'model': model_name},
                headers={'Content-Type': 'application/json'}
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {'status': 'error', 'message': f'HTTP Error {response.status_code}'}
        except requests.exceptions.RequestException as e:
            return {'status': 'error', 'message': f'Connection error: {str(e)}'}
    
    def unload_model(self):
        """卸载模型"""
        try:
            response = requests.post(f"{self.server_url}/api/unload_model")
            if response.status_code == 200:
                return response.json()
            else:
                return {'status': 'error', 'message': f'HTTP Error {response.status_code}'}
        except requests.exceptions.RequestException as e:
            return {'status': 'error', 'message': f'Connection error: {str(e)}'}
    
    def generate(self, prompt, model=None, temperature=0.7, max_tokens=1024):
        """生成文本"""
        try:
            payload = {
                'prompt': prompt,
                'temperature': temperature,
                'max_tokens': max_tokens
            }
            if model:
                payload['model'] = model
            
            response = requests.post(
                f"{self.server_url}/api/generate",
                json=payload,
                headers={'Content-Type': 'application/json'},
                timeout=60
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {'status': 'error', 'message': f'HTTP Error {response.status_code}'}
        except requests.exceptions.Timeout:
            return {'status': 'error', 'message': 'Request timed out'}
        except requests.exceptions.RequestException as e:
            return {'status': 'error', 'message': f'Connection error: {str(e)}'}
    
    def interactive_mode(self):
        """交互式模式"""
        print("🚀 Claude Code API Client - Interactive Mode")
        print("=" * 50)
        
        # 检查服务器状态
        status = self.get_status()
        if status.get('status') == 'error':
            print(f"❌ Cannot connect to server: {status.get('message')}")
            return
        
        print(f"✅ Connected to {self.server_url}")
        print(f"📦 Current model: {status.get('current_model', 'None')}")
        print(f"🌐 Ollama status: {'✅ Running' if status.get('ollama_running') else '❌ Not running'}")
        print("\n💡 Commands:")
        print("  /exit              - Exit the program")
        print("  /clear             - Clear conversation history")
        print("  /model <model>     - Switch AI model")
        print("  /help              - Show this help")
        print("  /status            - Show server status")
        print("  /models            - List available models")
        print("  /resources         - Show system resources")
        print("  /load <model>      - Load a model")
        print("  /unload            - Unload current model")
        print("  [message]          - Send message to AI")
        print()
        
        while True:
            try:
                user_input = input("Claude> ").strip()
                
                # 支持斜杠命令和无斜杠命令
                command = user_input.lower()
                if command.startswith('/'):
                    command = command[1:]
                
                if command == 'exit':
                    print("👋 Goodbye!")
                    break
                
                elif command == 'clear':
                    print("\n✅ Conversation history cleared")
                
                elif command == 'status':
                    status = self.get_status()
                    if status.get('status') == 'running':
                        print(f"\n📊 Server Status:")
                        print(f"   Port: {status.get('port')}")
                        print(f"   Current Model: {status.get('current_model', 'None')}")
                        print(f"   Default Model: {status.get('default_model')}")
                        print(f"   Ollama: {'✅ Running' if status.get('ollama_running') else '❌ Not running'}")
                    else:
                        print(f"❌ {status.get('message')}")
                
                elif command == 'models':
                    models = self.get_models()
                    if models.get('models'):
                        print("\n📦 Available Models:")
                        for model in models['models']:
                            print(f"   - {model}")
                    else:
                        print("❌ No models available")
                
                elif command == 'resources':
                    resources = self.get_resources()
                    print("\n🔧 System Resources:")
                    print(f"   Memory: {'✅' if resources.get('memory_ok') else '❌'}")
                    print(f"     Required: {resources.get('required_memory_gb')} GB")
                    print(f"     Available: {resources.get('available_memory_gb'):.1f} GB")
                    print(f"   GPU: {'✅' if resources.get('gpu_ok') else '❌'}")
                    print(f"     Required: {resources.get('required_gpu_gb')} GB")
                    print(f"     Available: {resources.get('available_gpu_gb'):.1f} GB")
                
                elif command.startswith('model '):
                    model_name = command[6:].strip()
                    if model_name:
                        print(f"\n🔄 Switching to model: {model_name}...")
                        result = self.load_model(model_name)
                        if result.get('status') == 'success':
                            print(f"✅ {result.get('message')}")
                        else:
                            print(f"❌ {result.get('message')}")
                    else:
                        print("❌ Please specify a model name")
                
                elif command.startswith('load '):
                    model_name = command[5:].strip()
                    if model_name:
                        print(f"\n🔄 Loading model: {model_name}...")
                        result = self.load_model(model_name)
                        if result.get('status') == 'success':
                            print(f"✅ {result.get('message')}")
                        else:
                            print(f"❌ {result.get('message')}")
                    else:
                        print("❌ Please specify a model name")
                
                elif command == 'unload':
                    print("\n🔄 Unloading model...")
                    result = self.unload_model()
                    if result.get('status') == 'success':
                        print(f"✅ {result.get('message')}")
                    else:
                        print(f"❌ {result.get('message')}")
                
                elif command == 'help':
                    print("\n💡 Commands:")
                    print("  /exit              - Exit the program")
                    print("  /clear             - Clear conversation history")
                    print("  /model <model>     - Switch AI model")
                    print("  /help              - Show this help")
                    print("  /status            - Show server status")
                    print("  /models            - List available models")
                    print("  /resources         - Show system resources")
                    print("  /load <model>      - Load a model")
                    print("  /unload            - Unload current model")
                    print("  [message]          - Send message to AI")
                
                elif user_input:
                    print("\n🤖 Thinking...")
                    result = self.generate(user_input)
                    if result.get('status') == 'success':
                        print(f"\nClaude: {result.get('response')}")
                        usage = result.get('usage', {})
                        print(f"\n📊 Usage: {usage.get('input_tokens', 0)} in, {usage.get('output_tokens', 0)} out")
                    else:
                        print(f"\n❌ {result.get('message')}")
                
                print()
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"\n❌ Unexpected error: {str(e)}")
    
    def batch_mode(self, prompt, model=None, temperature=0.7, max_tokens=1024):
        """批量模式"""
        print("🚀 Claude Code API Client - Batch Mode")
        print("=" * 50)
        
        # 检查服务器状态
        status = self.get_status()
        if status.get('status') == 'error':
            print(f"❌ Cannot connect to server: {status.get('message')}")
            return
        
        print(f"✅ Connected to {self.server_url}")
        print(f"📝 Prompt: {prompt[:100]}..." if len(prompt) > 100 else f"📝 Prompt: {prompt}")
        print("🤖 Generating response...")
        
        result = self.generate(prompt, model, temperature, max_tokens)
        
        if result.get('status') == 'success':
            print("\n✅ Response:")
            print(result.get('response'))
            usage = result.get('usage', {})
            print(f"\n📊 Usage: {usage.get('input_tokens', 0)} input tokens, {usage.get('output_tokens', 0)} output tokens")
        else:
            print(f"\n❌ Error: {result.get('message')}")

def main():
    parser = argparse.ArgumentParser(description='Claude Code API Client')
    parser.add_argument('--server', type=str, default='http://localhost:11444', help='Server URL')
    parser.add_argument('--prompt', type=str, help='Prompt for batch mode')
    parser.add_argument('--model', type=str, help='Model to use')
    parser.add_argument('--temperature', type=float, default=0.7, help='Temperature')
    parser.add_argument('--max-tokens', type=int, default=1024, help='Max tokens')
    
    args = parser.parse_args()
    
    client = ClaudeCodeAPIClient(args.server)
    
    if args.prompt:
        # 批量模式
        client.batch_mode(args.prompt, args.model, args.temperature, args.max_tokens)
    else:
        # 交互式模式
        client.interactive_mode()

if __name__ == '__main__':
    main()
