# Claude Code 本地模型 - 快速开始

## 🎯 成功！Claude Code 现在可以连接本地 Ollama 模型了！

## 🚀 快速启动

### 1. 确保 Ollama 已安装并运行

```bash
# 启动 Ollama 服务器
ollama serve

# 拉取 gemma3:4b 模型
ollama pull gemma3:4b
```

### 2. 运行演示（推荐）

```bash
node demo-claude.js
```

这将展示 Claude Code 的基本功能，包括：
- 回答问题
- 生成创意内容
- 解释复杂概念

### 3. 启动交互式界面

```bash
./start-simple.sh
```

现在你可以看到完整的 Claude Code 界面：

```
🚀 Claude Code - Local Model Edition
📦 Model: gemma3:4b
🌐 Server: http://localhost:11434
💡 Type "exit" to quit, "clear" to clear history

Claude> 
```

## 📋 可用命令

在交互式界面中，你可以使用以下命令：

- `exit` - 退出程序
- `clear` - 清除对话历史
- `help` - 显示帮助信息
- 输入任何问题开始对话

## ⚙️ 自定义配置

### 使用不同的模型

```bash
CLAUDE_CODE_LOCAL_MODEL=llama3:8b ./start-simple.sh
```

### 自定义服务器地址

```bash
CLAUDE_CODE_LOCAL_BASE_URL=http://your-server:11434 ./start-simple.sh
```

### 支持的模型

你可以使用 Ollama 支持的任何模型：

```bash
# 拉取其他模型
ollama pull llama3:70b
ollama pull mixtral:8x7b
ollama pull phi3:mini

# 使用自定义模型
CLAUDE_CODE_LOCAL_MODEL=llama3:70b ./start-simple.sh
```

## 🎯 功能特点

✅ **完全本地运行** - 无需联网，保护隐私  
✅ **支持多种模型** - 兼容所有 Ollama 模型  
✅ **交互式界面** - 类似原版 Claude 的用户体验  
✅ **环境变量配置** - 灵活配置模型和服务器  
✅ **对话历史** - 支持多轮对话  
✅ **错误处理** - 友好的错误提示  

## 🛠️ 技术实现

- **后端**: Ollama API (本地运行)
- **模型**: 默认 gemma3:4b，可自定义
- **接口**: 命令行交互式界面
- **兼容性**: Node.js 18+

## 📁 文件说明

- `demo-claude.js` - 演示脚本，展示功能
- `start-simple.sh` - 启动交互式界面
- `local-model-client.js` - 本地模型客户端
- `simple-claude.js` - 简化版 Claude 界面

## 🎉 恭喜！

你现在成功运行了连接本地 Ollama 模型的 Claude Code！

**享受本地 AI 的强大功能吧！** 🚀
