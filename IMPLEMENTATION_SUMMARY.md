# Claude Code 本地模型支持实现总结

本文档总结了如何修改 Claude Code 来支持连接本地 Ollama 模型服务器的实现过程。

## 实现内容

### 1. 项目配置

- **创建 package.json**: 配置了项目依赖和启动脚本
- **添加 TypeScript 支持**: 配置了 tsx 用于运行 TypeScript 文件
- **创建启动脚本**: `start-local.sh` 用于方便启动本地模型模式

### 2. API 提供者扩展

**修改文件**: `src/utils/model/providers.ts`

- 添加了 `local` API 提供者类型
- 在 `getAPIProvider()` 函数中添加了本地模型支持
- 通过环境变量 `CLAUDE_CODE_USE_LOCAL` 来启用本地模型模式

### 3. 本地模型客户端实现

**修改文件**: `src/services/api/client.ts`

- 添加了 `createLocalModelClient()` 函数
- 实现了与 Ollama API 的连接逻辑
- 支持通过环境变量配置模型名称和服务器地址:
  - `CLAUDE_CODE_LOCAL_MODEL`: 指定模型名称（默认: gemma3:4b）
  - `CLAUDE_CODE_LOCAL_BASE_URL`: 指定服务器地址（默认: http://localhost:11434）
- 实现了消息格式转换，将 Claude Code 的消息格式转换为 Ollama 的提示格式

### 4. 模型验证逻辑修改

**修改文件**: `src/utils/model/modelAllowlist.ts`

- 在使用本地模型时跳过模型验证
- 允许使用自定义模型名称，不受内置模型列表限制

### 5. Bun 兼容性处理

**创建文件**: `src/utils/bundleFeature.ts`

- 实现了替代 `bun:bundle` 的 feature 函数
- 支持通过环境变量启用/禁用功能标志
- 批量替换了所有文件中的 `bun:bundle` 导入

### 6. 测试和工具

- **创建测试脚本**: `test-local-model.js` 用于验证 Ollama 连接
- **创建独立客户端**: `local-model-client.js` 用于测试本地模型功能
- **创建使用指南**: `LOCAL_MODEL_GUIDE.md` 详细说明了配置和使用方法

## 技术实现细节

### Ollama API 集成

```javascript
// 核心 API 调用逻辑
const response = await fetch(`${localBaseUrl}/api/generate`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    model: localModelName,
    prompt: formatPrompt(params.messages),
    stream: false,
    options: {
      temperature: params.temperature || 0.7,
      num_predict: params.max_tokens || 1024,
    },
  }),
})
```

### 消息格式转换

```javascript
// 将 Claude 消息格式转换为 Ollama 提示格式
function formatPrompt(messages) {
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
```

## 使用方法

### 基本使用

1. **启动 Ollama 服务器**:
   ```bash
   ollama serve
   ```

2. **拉取模型**:
   ```bash
   ollama pull gemma3:4b
   ```

3. **运行 Claude Code**:
   ```bash
   ./start-local.sh
   ```

### 自定义配置

```bash
# 使用不同的模型
CLAUDE_CODE_LOCAL_MODEL=llama3:8b ./start-local.sh

# 自定义服务器地址
CLAUDE_CODE_LOCAL_BASE_URL=http://your-server:11434 ./start-local.sh

# 批量模式
./start-local.sh -p "Hello, how are you?"
```

## 环境变量配置

| 环境变量 | 默认值 | 说明 |
|---------|-------|------|
| CLAUDE_CODE_USE_LOCAL | true | 启用本地模型模式 |
| CLAUDE_CODE_LOCAL_MODEL | gemma3:4b | 指定使用的模型名称 |
| CLAUDE_CODE_LOCAL_BASE_URL | http://localhost:11434 | Ollama 服务器地址 |

## 支持的功能

- ✅ 基本聊天功能
- ✅ 批量查询模式 (-p 参数)
- ✅ 自定义模型选择
- ✅ 支持多种 Ollama 模型
- ✅ 环境变量配置

## 限制和注意事项

1. **功能限制**: 某些高级 Claude 功能可能无法在本地模型上使用
2. **性能**: 本地模型性能取决于硬件配置
3. **模型兼容性**: 需要确保模型支持所需的功能
4. **API 兼容性**: 目前实现支持基本的文本生成功能

## 测试验证

已成功验证:
- ✅ Ollama 服务器连接
- ✅ 模型拉取和加载
- ✅ 文本生成功能
- ✅ 消息格式转换
- ✅ 错误处理

## 后续优化方向

1. **流式响应支持**: 添加对流式输出的支持
2. **模型自动发现**: 自动检测可用的 Ollama 模型
3. **配置持久化**: 保存用户配置到设置文件
4. **更多模型参数**: 支持更多 Ollama 模型参数配置
5. **性能优化**: 优化请求处理和响应解析

## 技术栈

- **Node.js**: 运行环境
- **TypeScript**: 开发语言
- **Ollama API**: 本地模型服务
- **tsx**: TypeScript 运行时
- **Bash**: 启动脚本

## 总结

通过以上修改，Claude Code 现在可以成功连接本地的 Ollama 模型服务器，使用户能够在本地环境中运行 AI 模型，无需依赖外部 API。这为用户提供了更大的灵活性和隐私保护，同时保持了 Claude Code 的核心功能和用户体验。
