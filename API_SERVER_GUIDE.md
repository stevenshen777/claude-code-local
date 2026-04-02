# Claude Code API Server - 使用指南

## 🎯 概述

Claude Code API Server 是一个本地模型服务器，提供HTTP API接口，支持Ollama集成，允许远程访问本地AI模型。

## 🚀 快速开始

### 1. 启动服务器

```bash
# 使用默认配置（端口11444，模型gemma3:4b）
python3 claudecode-api-server.py

# 自定义端口和模型
python3 claudecode-api-server.py --port 12345 --model llama3:8b
```

### 2. 启动客户端

```bash
# 交互式模式
python3 claudecode-api-client.py

# 指定服务器地址
python3 claudecode-api-client.py --server http://localhost:11444

# 批量模式
python3 claudecode-api-client.py --prompt "Hello, how are you?" --model gemma3:4b
```

## 📋 API接口

### 服务器API端点

#### GET /api/status
获取服务器状态
```bash
curl http://localhost:11444/api/status
```

#### GET /api/models
获取可用模型列表
```bash
curl http://localhost:11444/api/models
```

#### GET /api/resources
获取系统资源信息
```bash
curl http://localhost:11444/api/resources
```

#### POST /api/generate
生成文本
```bash
curl -X POST http://localhost:11444/api/generate \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Hello, how are you?",
    "model": "gemma3:4b",
    "temperature": 0.7,
    "max_tokens": 1024
  }'
```

#### POST /api/load_model
加载模型
```bash
curl -X POST http://localhost:11444/api/load_model \
  -H "Content-Type: application/json" \
  -d '{"model": "gemma3:4b"}'
```

#### POST /api/unload_model
卸载模型
```bash
curl -X POST http://localhost:11444/api/unload_model
```

## ⚙️ 服务器功能特点

### 资源管理

✅ **资源预估** - 在加载模型前检查系统资源是否足够  
✅ **GPU资源管理** - 支持GPU内存检查和释放  
✅ **单模型限制** - 每次只能装载一个模型，避免资源冲突  
✅ **自动释放** - 卸载模型时释放GPU资源  

### 模型管理

✅ **模型检查** - 自动检查模型是否可用，不存在则自动拉取  
✅ **模型切换** - 支持动态切换不同模型  
✅ **状态追踪** - 实时跟踪当前加载的模型  

### 监控功能

✅ **系统状态** - 提供服务器运行状态监控  
✅ **资源监控** - 实时显示内存和GPU使用情况  
✅ **Ollama集成** - 自动检查Ollama服务状态  

## 🎯 客户端功能

### 交互式模式

进入交互式界面，可以：
- 查看服务器状态
- 列出可用模型
- 加载/卸载模型
- 发送消息给AI
- 查看系统资源

```bash
python3 claudecode-api-client.py
```

### 批量模式

直接发送提示并获取响应：
```bash
python3 claudecode-api-client.py --prompt "Explain quantum computing" --model gemma3:4b
```

## ⚙️ 配置选项

### 服务器参数

```bash
--port          # 服务器端口（默认：11444）
--model         # 默认模型（默认：gemma3:4b）
```

### 客户端参数

```bash
--server        # 服务器地址（默认：http://localhost:11444）
--prompt        # 提示文本（批量模式）
--model         # 指定模型
--temperature   # 温度参数（默认：0.7）
--max-tokens    # 最大token数（默认：1024）
```

## 🛠️ 技术要求

### 系统要求
- Python 3.7+
- requests库（客户端）
- Ollama服务运行中

### 安装依赖

```bash
pip install requests
```

## 📊 资源预估

服务器会根据模型类型预估所需资源：

| 模型 | 内存需求 | GPU内存需求 |
|------|---------|------------|
| gemma3:4b | 8GB | 4GB |
| llama3:8b | 16GB | 8GB |
| llama3:70b | 80GB | 40GB |
| mixtral:8x7b | 64GB | 32GB |
| phi3:mini | 4GB | 2GB |

## 🔧 故障排除

### 常见问题

1. **Ollama未运行**
   ```bash
   ollama serve
   ```

2. **模型不存在**
   ```bash
   ollama pull gemma3:4b
   ```

3. **端口被占用**
   ```bash
   python3 claudecode-api-server.py --port 12345
   ```

4. **资源不足**
   - 尝试使用更小的模型
   - 关闭其他占用资源的程序

## 🎯 使用示例

### 启动服务器
```bash
python3 claudecode-api-server.py --port 11444 --model gemma3:4b
```

### 客户端交互
```bash
python3 claudecode-api-client.py

Claude> status
📊 Server Status:
   Port: 11444
   Current Model: gemma3:4b
   Default Model: gemma3:4b
   Ollama: ✅ Running

Claude> models
📦 Available Models:
   - gemma3:4b
   - llama3:8b
   - phi3:mini

Claude> Hello, how are you?
🤖 Thinking...

Claude: I'm doing well, thank you! How can I help you today?

📊 Usage: 12 in, 25 out
```

### 批量请求
```bash
python3 claudecode-api-client.py --prompt "Write a short poem about AI" --model gemma3:4b
```

## 🚀 部署建议

### 生产环境
- 使用systemd管理服务
- 配置防火墙允许端口访问
- 设置适当的资源限制

### 安全性
- 限制API访问范围
- 使用HTTPS（生产环境）
- 实现认证机制

## 📝 日志说明

服务器会输出以下日志信息：
- 启动状态
- 请求处理
- 错误信息
- 资源使用情况

## 🎉 恭喜！

现在你拥有了一个功能完整的Claude Code API服务器和客户端，可以远程访问本地AI模型了！

**享受AI的强大功能吧！** 🚀
