#!/usr/bin/env python3
"""
Claude Code API Server
提供本地模型服务，支持Ollama集成
"""

import argparse
import json
import os
import sys
import threading
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import subprocess
import re

class ClaudeCodeAPIServer:
    def __init__(self, port=11444, model="gemma3:4b"):
        self.port = port
        self.model = model
        self.current_model = None
        self.server = None
        self.server_thread = None
        self.is_running = False
        self.ollama_running = False
        
    def check_ollama_status(self):
        """检查Ollama是否运行"""
        try:
            result = subprocess.run(['curl', '-s', 'http://localhost:11434/api/tags'], 
                                 capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                self.ollama_running = True
                return True
            else:
                self.ollama_running = False
                return False
        except:
            self.ollama_running = False
            return False
    
    def get_available_models(self):
        """获取可用的模型列表"""
        if not self.check_ollama_status():
            return []
        
        try:
            result = subprocess.run(['curl', '-s', 'http://localhost:11434/api/tags'], 
                                 capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                data = json.loads(result.stdout)
                return [model['name'] for model in data.get('models', [])]
            return []
        except:
            return []
    
    def estimate_model_resources(self, model_name):
        """预估模型资源需求"""
        model_info = {
            'gemma3:4b': {'memory_gb': 8, 'gpu_memory_gb': 4},
            'llama3:8b': {'memory_gb': 16, 'gpu_memory_gb': 8},
            'llama3:70b': {'memory_gb': 80, 'gpu_memory_gb': 40},
            'mixtral:8x7b': {'memory_gb': 64, 'gpu_memory_gb': 32},
            'phi3:mini': {'memory_gb': 4, 'gpu_memory_gb': 2},
        }
        
        for model_pattern, resources in model_info.items():
            if model_pattern in model_name.lower():
                return resources
        
        return {'memory_gb': 16, 'gpu_memory_gb': 8}
    
    def check_system_resources(self, model_name):
        """检查系统资源是否足够"""
        resources = self.estimate_model_resources(model_name)
        
        # 检查系统内存
        try:
            with open('/proc/meminfo', 'r') as f:
                for line in f:
                    if line.startswith('MemTotal:'):
                        total_memory = int(line.split()[1]) / 1024 / 1024  # GB
                        break
        except:
            total_memory = 16  # 默认16GB
        
        # 检查GPU内存（简化版）
        try:
            result = subprocess.run(['nvidia-smi', '--query-gpu=memory.total', '--format=csv,noheader,nounits'],
                                 capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                gpu_memory = float(result.stdout.strip()) / 1024  # GB
            else:
                gpu_memory = 8  # 默认8GB
        except:
            gpu_memory = 8
        
        memory_ok = total_memory >= resources['memory_gb'] * 0.8
        gpu_ok = gpu_memory >= resources['gpu_memory_gb'] * 0.8
        
        return {
            'memory_ok': memory_ok,
            'gpu_ok': gpu_ok,
            'required_memory_gb': resources['memory_gb'],
            'available_memory_gb': total_memory,
            'required_gpu_gb': resources['gpu_memory_gb'],
            'available_gpu_gb': gpu_memory
        }
    
    def load_model(self, model_name):
        """加载模型"""
        if self.current_model == model_name:
            return {'status': 'success', 'message': 'Model already loaded'}
        
        # 检查资源
        resources = self.check_system_resources(model_name)
        if not resources['memory_ok'] or not resources['gpu_ok']:
            return {
                'status': 'error',
                'message': 'Insufficient resources',
                'details': resources
            }
        
        # 卸载当前模型
        if self.current_model:
            self.unload_model()
        
        # 测试模型加载
        try:
            test_prompt = "test"
            result = subprocess.run([
                'curl', '-s', '-X', 'POST', 'http://localhost:11434/api/generate',
                '-H', 'Content-Type: application/json',
                '-d', json.dumps({
                    'model': model_name,
                    'prompt': test_prompt,
                    'stream': False,
                    'options': {
                        'num_predict': 1
                    }
                })
            ], capture_output=True, text=True, timeout=30)
            
            if result.returncode == 0:
                data = json.loads(result.stdout)
                if 'response' in data:
                    self.current_model = model_name
                    return {'status': 'success', 'message': f'Model {model_name} loaded successfully'}
                else:
                    return {'status': 'error', 'message': f'Failed to load model: {data.get("error", "Unknown error")}'}
            else:
                return {'status': 'error', 'message': f'Failed to connect to Ollama: {result.stderr}'}
                
        except subprocess.TimeoutExpired:
            return {'status': 'error', 'message': 'Model loading timed out'}
        except Exception as e:
            return {'status': 'error', 'message': f'Error loading model: {str(e)}'}
    
    def unload_model(self):
        """卸载模型（释放资源）"""
        if self.current_model:
            # Ollama会自动管理资源，这里主要是重置状态
            self.current_model = None
            return {'status': 'success', 'message': 'Model unloaded'}
        return {'status': 'success', 'message': 'No model loaded'}
    
    def generate_text(self, prompt, model=None, temperature=0.7, max_tokens=1024):
        """生成文本"""
        target_model = model or self.current_model or self.model
        
        if not target_model:
            return {'status': 'error', 'message': 'No model loaded'}
        
        try:
            response = subprocess.run([
                'curl', '-s', '-X', 'POST', 'http://localhost:11434/api/generate',
                '-H', 'Content-Type: application/json',
                '-d', json.dumps({
                    'model': target_model,
                    'prompt': prompt,
                    'stream': False,
                    'options': {
                        'temperature': temperature,
                        'num_predict': max_tokens
                    }
                })
            ], capture_output=True, text=True, timeout=60)
            
            if response.returncode == 0:
                data = json.loads(response.stdout)
                if 'response' in data:
                    return {
                        'status': 'success',
                        'response': data['response'],
                        'model': target_model,
                        'usage': {
                            'input_tokens': data.get('prompt_eval_count', 0),
                            'output_tokens': data.get('eval_count', 0)
                        }
                    }
                else:
                    return {'status': 'error', 'message': data.get('error', 'Unknown error')}
            else:
                return {'status': 'error', 'message': f'API error: {response.stderr}'}
                
        except subprocess.TimeoutExpired:
            return {'status': 'error', 'message': 'Generation timed out'}
        except Exception as e:
            return {'status': 'error', 'message': f'Error generating text: {str(e)}'}
    
    def start_server(self):
        """启动HTTP服务器"""
        class RequestHandler(BaseHTTPRequestHandler):
            server_instance = self
            
            def do_GET(self):
                parsed_path = urlparse(self.path)
                query_params = parse_qs(parsed_path.query)
                
                if parsed_path.path == '/api/status':
                    self.handle_status()
                elif parsed_path.path == '/api/models':
                    self.handle_models()
                elif parsed_path.path == '/api/resources':
                    self.handle_resources()
                else:
                    self.send_error(404, 'Not Found')
            
            def do_POST(self):
                parsed_path = urlparse(self.path)
                
                if parsed_path.path == '/api/generate':
                    self.handle_generate()
                elif parsed_path.path == '/api/load_model':
                    self.handle_load_model()
                elif parsed_path.path == '/api/unload_model':
                    self.handle_unload_model()
                else:
                    self.send_error(404, 'Not Found')
            
            def handle_status(self):
                status = {
                    'status': 'running',
                    'port': self.server_instance.port,
                    'current_model': self.server_instance.current_model,
                    'default_model': self.server_instance.model,
                    'ollama_running': self.server_instance.ollama_running
                }
                self.send_json_response(200, status)
            
            def handle_models(self):
                models = self.server_instance.get_available_models()
                self.send_json_response(200, {'models': models})
            
            def handle_resources(self):
                model = self.server_instance.current_model or self.server_instance.model
                resources = self.server_instance.check_system_resources(model)
                self.send_json_response(200, resources)
            
            def handle_generate(self):
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length)
                
                try:
                    data = json.loads(post_data.decode('utf-8'))
                    prompt = data.get('prompt', '')
                    model = data.get('model')
                    temperature = data.get('temperature', 0.7)
                    max_tokens = data.get('max_tokens', 1024)
                    
                    result = self.server_instance.generate_text(prompt, model, temperature, max_tokens)
                    self.send_json_response(200, result)
                    
                except json.JSONDecodeError:
                    self.send_error(400, 'Invalid JSON')
            
            def handle_load_model(self):
                content_length = int(self.headers.get('Content-Length', 0))
                post_data = self.rfile.read(content_length)
                
                try:
                    data = json.loads(post_data.decode('utf-8'))
                    model_name = data.get('model')
                    
                    if not model_name:
                        self.send_error(400, 'Model name is required')
                        return
                    
                    result = self.server_instance.load_model(model_name)
                    self.send_json_response(200, result)
                    
                except json.JSONDecodeError:
                    self.send_error(400, 'Invalid JSON')
            
            def handle_unload_model(self):
                result = self.server_instance.unload_model()
                self.send_json_response(200, result)
            
            def send_json_response(self, status_code, data):
                self.send_response(status_code)
                self.send_header('Content-Type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps(data).encode('utf-8'))
            
            def log_message(self, format, *args):
                print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")
        
        self.server = HTTPServer(('0.0.0.0', self.port), RequestHandler)
        self.is_running = True
        
        print(f"🚀 Claude Code API Server starting on port {self.port}")
        print(f"📦 Default model: {self.model}")
        print(f"🌐 Ollama status: {'✅ Running' if self.check_ollama_status() else '❌ Not running'}")
        
        try:
            self.server.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Server stopped")
            self.is_running = False
    
    def stop_server(self):
        """停止服务器"""
        if self.server:
            self.server.shutdown()
            self.is_running = False
            print("✅ Server stopped gracefully")
    
    def run(self):
        """运行服务器"""
        # 直接在主线程启动服务器，而不是创建新线程
        try:
            self.start_server()
        except KeyboardInterrupt:
            self.stop_server()

def main():
    parser = argparse.ArgumentParser(description='Claude Code API Server')
    parser.add_argument('--port', type=int, default=11444, help='Server port')
    parser.add_argument('--model', type=str, default='gemma3:4b', help='Default model')
    
    args = parser.parse_args()
    
    print("🚀 Starting Claude Code API Server...")
    print(f"📦 Configured model: {args.model}")
    print(f"🌐 Server port: {args.port}")
    print()
    
    server = ClaudeCodeAPIServer(port=args.port, model=args.model)
    
    # 检查Ollama状态
    print("🔍 Checking Ollama status...")
    if not server.check_ollama_status():
        print("❌ ERROR: Ollama is not running!")
        print("Please start Ollama first:")
        print("  ollama serve")
        sys.exit(1)
    print("✅ Ollama is running")
    
    # 检查模型是否可用
    print(f"🔍 Checking if model '{args.model}' is available...")
    available_models = server.get_available_models()
    
    if not available_models:
        print("❌ ERROR: No models available in Ollama")
        print("Please pull at least one model:")
        print(f"  ollama pull {args.model}")
        sys.exit(1)
    
    if args.model not in available_models:
        print(f"⚠️  Model '{args.model}' not found")
        print(f"Available models: {available_models}")
        print(f"Pulling model '{args.model}'...")
        try:
            result = subprocess.run(['ollama', 'pull', args.model], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ Model '{args.model}' pulled successfully")
            else:
                print(f"❌ Failed to pull model: {result.stderr}")
                sys.exit(1)
        except Exception as e:
            print(f"❌ Error pulling model: {str(e)}")
            sys.exit(1)
    else:
        print(f"✅ Model '{args.model}' is available")
    
    # 检查资源
    print("🔍 Checking system resources...")
    resources = server.check_system_resources(args.model)
    if not resources['memory_ok']:
        print(f"❌ ERROR: Insufficient memory")
        print(f"Required: {resources['required_memory_gb']} GB, Available: {resources['available_memory_gb']:.1f} GB")
        sys.exit(1)
    if not resources['gpu_ok']:
        print(f"⚠️  Warning: GPU memory may be insufficient")
        print(f"Required: {resources['required_gpu_gb']} GB, Available: {resources['available_gpu_gb']:.1f} GB")
    print("✅ System resources check passed")
    
    print()
    print("🎉 All checks passed! Starting server...")
    print()
    
    # 启动服务器
    server.run()

if __name__ == '__main__':
    main()
