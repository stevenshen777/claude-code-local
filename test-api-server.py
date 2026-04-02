#!/usr/bin/env python3
"""
测试脚本：验证Claude Code API服务器的所有功能
"""

import requests
import json
import time

BASE_URL = "http://localhost:11444"

def test_status():
    """测试服务器状态"""
    print("🔍 Testing server status...")
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Status: {data.get('status')}")
            print(f"   Port: {data.get('port')}")
            print(f"   Current model: {data.get('current_model')}")
            print(f"   Default model: {data.get('default_model')}")
            print(f"   Ollama: {'✅ Running' if data.get('ollama_running') else '❌ Not running'}")
            return True
        else:
            print(f"❌ Failed to get status: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_models():
    """测试模型列表"""
    print("\n🔍 Testing model list...")
    try:
        response = requests.get(f"{BASE_URL}/api/models")
        if response.status_code == 200:
            data = response.json()
            models = data.get('models', [])
            print(f"✅ Found {len(models)} models:")
            for model in models:
                print(f"   - {model}")
            return models
        else:
            print(f"❌ Failed to get models: HTTP {response.status_code}")
            return []
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return []

def test_resources():
    """测试资源信息"""
    print("\n🔍 Testing system resources...")
    try:
        response = requests.get(f"{BASE_URL}/api/resources")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Memory: {'✅' if data.get('memory_ok') else '❌'}")
            print(f"   Required: {data.get('required_memory_gb')} GB")
            print(f"   Available: {data.get('available_memory_gb'):.1f} GB")
            print(f"✅ GPU: {'✅' if data.get('gpu_ok') else '❌'}")
            print(f"   Required: {data.get('required_gpu_gb')} GB")
            print(f"   Available: {data.get('available_gpu_gb'):.1f} GB")
            return True
        else:
            print(f"❌ Failed to get resources: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_load_model(model_name):
    """测试加载模型"""
    print(f"\n🔍 Testing model loading: {model_name}...")
    try:
        response = requests.post(
            f"{BASE_URL}/api/load_model",
            json={'model': model_name},
            headers={'Content-Type': 'application/json'}
        )
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print(f"✅ {data.get('message')}")
                return True
            else:
                print(f"❌ Failed to load model: {data.get('message')}")
                return False
        else:
            print(f"❌ Failed to load model: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_unload_model():
    """测试卸载模型"""
    print("\n🔍 Testing model unloading...")
    try:
        response = requests.post(f"{BASE_URL}/api/unload_model")
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                print(f"✅ {data.get('message')}")
                return True
            else:
                print(f"❌ Failed to unload model: {data.get('message')}")
                return False
        else:
            print(f"❌ Failed to unload model: HTTP {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def test_generate(prompt, model=None):
    """测试文本生成"""
    print(f"\n🔍 Testing text generation...")
    print(f"   Prompt: {prompt[:50]}..." if len(prompt) > 50 else f"   Prompt: {prompt}")
    
    payload = {
        'prompt': prompt,
        'temperature': 0.7,
        'max_tokens': 100
    }
    if model:
        payload['model'] = model
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/generate",
            json=payload,
            headers={'Content-Type': 'application/json'},
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                response_text = data.get('response', '')
                print(f"✅ Generated response:")
                print(f"   {response_text[:100]}..." if len(response_text) > 100 else f"   {response_text}")
                usage = data.get('usage', {})
                print(f"   Usage: {usage.get('input_tokens', 0)} in, {usage.get('output_tokens', 0)} out")
                return True
            else:
                print(f"❌ Failed to generate: {data.get('message')}")
                return False
        else:
            print(f"❌ Failed to generate: HTTP {response.status_code}")
            return False
    except requests.exceptions.Timeout:
        print(f"❌ Request timed out")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    print("🚀 Testing Claude Code API Server")
    print("=" * 50)
    
    # 测试服务器状态
    if not test_status():
        print("\n❌ Server not running. Please start the server first.")
        return
    
    # 测试模型列表
    models = test_models()
    if not models:
        print("\n❌ No models available")
        return
    
    # 测试资源信息
    test_resources()
    
    # 测试模型加载
    test_model = models[0]  # 使用第一个可用模型
    if test_load_model(test_model):
        # 测试文本生成
        test_generate("Hello, how are you?", test_model)
        
        # 测试卸载模型
        test_unload_model()
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")

if __name__ == '__main__':
    main()
