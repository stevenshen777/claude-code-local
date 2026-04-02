# 本地模型配置指南

本文档指导如何配置 Claude Code 连接本地的 Ollama 模型服务器。

## 前提条件

1. **安装 Ollama**:
   ```bash
   # 从官网下载并安装 Ollama
   # https://ollama.com/download
   ```

2. **拉取 Gemma3:4b 模型**:
   ```bash
   ollama pull gemma3:4b
   ```

3. **启动 Ollama 服务器**:
   ```bash
   ollama serve
   ```

## 快速开始

### 1. 测试本地模型连接

```bash
node test-local-model.js
```

这将测试与 Ollama 服务器的连接并验证模型生成功能。

### 2. 使用启动脚本运行 Claude Code

```bash
./start-local.sh
```

这将启动 Claude Code 并连接到本地的 Ollama 模型服务器。

## 环境变量配置

您可以通过环境变量来自定义配置：

| 环境变量 | 默认值 | 说明 |
|---------|-------|------|
| CLAUDE_CODE_USE_LOCAL | true | 启用本地模型模式 |
| CLAUDE_CODE_LOCAL_MODEL | gemma3:4b | 指定使用的模型名称 |
| CLAUDE_CODE_LOCAL_BASE_URL | http://localhost:11434 | Ollama 服务器地址 |

### 示例：使用不同的模型

```bash
CLAUDE_CODE_LOCAL_MODEL=llama3:8b ./start-local.sh
```

## 支持的模型

您可以使用 Ollama 支持的任何模型，只需先拉取它们：

```bash
# 拉取其他模型示例
ollama pull llama3:70b
ollama pull mixtral:8x7b
ollama pull phi3:mini
```

然后使用相应的模型名称启动：

```bash
CLAUDE_CODE_LOCAL_MODEL=llama3:70b ./start-local.sh
```

## 故障排除

### 连接错误

如果出现连接错误，请检查：

1. Ollama 服务器是否正在运行：
   ```bash
   ollama serve
   ```

2. 服务器地址是否正确：
   ```bash
   CLAUDE_CODE_LOCAL_BASE_URL=http://localhost:11434 ./start-local.sh
   ```

3. 模型是否已安装：
   ```bash
   ollama list
   ```

### 模型加载错误

如果模型无法加载，请确保模型已正确拉取：

```bash
ollama pull gemma3:4b
```

## 高级配置

### 自定义 API 端点

如果您的 Ollama 服务器运行在不同的端口或地址：

```bash
CLAUDE_CODE_LOCAL_BASE_URL=http://your-server:11434 ./start-local.sh
```

### 批量模式

您也可以在批量模式下使用：

```bash
./start-local.sh -p "Hello, how are you?"
```

## 注意事项

1. **性能**: 本地模型的性能取决于您的硬件配置。较大的模型需要更多的内存和 GPU 资源。

2. **模型兼容性**: 确保您的系统满足模型的硬件要求。

3. **API 兼容性**: 目前实现支持基本的聊天功能，某些高级功能可能无法在本地模型上使用。

4. **更新**: 定期更新 Ollama 和模型以获得最佳性能和功能。

## 技术细节

本地模型支持通过以下方式实现：

1. 添加了 `local` API 提供者类型
2. 创建了本地模型客户端来连接 Ollama API
3. 修改了模型验证逻辑以允许自定义模型名称
4. 添加了环境变量支持来配置本地模型服务器

## 支持的命令

大多数 Claude Code 的基本命令都应该能在本地模型模式下工作，包括：

- 交互式对话
- 批量查询 (-p 参数)
- 模型切换 (/model 命令)

某些需要特定 Claude 功能的命令可能无法在本地模型上使用。
