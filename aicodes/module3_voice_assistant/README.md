# CardioAI 心血管健康语音助手 (模块3)

基于 Flask 的语音问答系统，集成 DeepSeek LLM 和阿里云 CosyVoice 语音合成，提供专业的心血管健康咨询和语音回答。

## 功能特性

- **DeepSeek LLM 问答**: 使用最新 DeepSeek 模型，扮演专业心血管健康顾问
- **CosyVoice 语音合成**: 阿里云高质量语音合成，音色自然流畅
- **实时语音播放**: 前端自动播放生成的语音回答
- **专业健康咨询**: 针对心血管疾病的专业建议和预防措施
- **响应式界面**: 美观的 Bootstrap 界面，支持移动设备

## 文件结构

```
module3_voice_assistant/
├── voice_assistant_app.py    # Flask 主应用
├── templates/
│   └── voice_index.html      # 前端界面
└── README.md                 # 本文件
```

## 环境要求

- Python 3.8+
- 虚拟环境 (推荐使用 conda 或 venv)

## 安装步骤

1. **激活虚拟环境**:
   ```bash
   conda activate AI_conding
   ```

2. **安装依赖包**:
   ```bash
   pip install -r ../../requirements.txt
   ```
   或单独安装:
   ```bash
   pip install flask python-dotenv langchain-openai dashscope
   ```

3. **配置 API 密钥**:
   编辑项目根目录下的 `.env` 文件:
   ```
   # DeepSeek API 配置
   DEEPSEEK_API_KEY1=your_actual_deepseek_api_key
   base_url1=https://api.deepseek.com

   # 阿里云 DashScope API 配置
   DASHSCOPE_API_KEY=your_actual_dashscope_api_key
   ```

   **获取 API 密钥**:
   - DeepSeek: https://platform.deepseek.com/
   - 阿里云 DashScope: https://dashscope.aliyun.com/

## 运行应用

在 `module3_voice_assistant` 目录下运行:

```bash
python voice_assistant_app.py
```

应用启动后，访问以下地址:
- **Web 界面**: http://127.0.0.1:5001
- **健康检查**: http://127.0.0.1:5001/api/health
- **服务信息**: http://127.0.0.1:5001/api/info

## API 接口

### POST /api/ask
接收用户问题，返回 LLM 回答和语音。

**请求格式**:
```json
{
  "question": "心血管疾病有哪些早期症状？"
}
```

**响应格式**:
```json
{
  "success": true,
  "question": "心血管疾病有哪些早期症状？",
  "text_answer": "心血管疾病的早期症状包括...",
  "audio_base64": "base64编码的MP3音频数据",
  "timestamp": "2026-01-30T12:00:00.000000",
  "answer_length": 256,
  "has_audio": true
}
```

### GET /api/health
健康检查端点，返回服务状态。

### GET /api/info
服务信息端点，返回功能和技术细节。

## 技术栈

- **后端**: Flask, Python
- **AI/ML**: DeepSeek LLM (通过 langchain-openai), 阿里云 CosyVoice
- **前端**: HTML5, CSS3, JavaScript, Bootstrap 5
- **音频**: HTML5 Audio, Base64 编码

## 核心配置

- **LLM 模型**: deepseek-chat
- **温度参数**: 0.7 (适当创造性)
- **最大令牌数**: 1000
- **TTS 模型**: cosyvoice-v2
- **TTS 音色**: longxiaochun_v2
- **音频格式**: MP3_22050HZ_MONO_256KBPS

## 系统提示词

应用使用专业的系统提示词，让 AI 扮演心血管健康顾问角色，确保回答:
1. 专业准确 - 基于医学事实和数据
2. 通俗易懂 - 用普通人能理解的语言解释
3. 实用建议 - 提供具体的健康建议和预防措施
4. 积极鼓励 - 给予患者积极的鼓励和支持
5. 风险提示 - 明确指出需要就医的情况

## 注意事项

1. **API 限额**: 注意 DeepSeek 和 DashScope 的 API 调用限额
2. **音频长度**: 文本超过 2000 字符会自动截断
3. **网络要求**: 需要稳定的网络连接访问外部 API
4. **浏览器支持**: 需要现代浏览器支持 HTML5 Audio 和 ES6

## 故障排除

### 常见问题

1. **LLM 初始化失败**
   - 检查 DeepSeek API 密钥是否正确
   - 确认网络可以访问 api.deepseek.com

2. **语音合成失败**
   - 检查 DashScope API 密钥是否正确
   - 确认文本长度不超过 2000 字符

3. **前端无法播放音频**
   - 检查浏览器控制台是否有错误
   - 确认返回的 audio_base64 数据不为空

4. **服务无法启动**
   - 检查端口 5001 是否被占用
   - 确认所有依赖包已正确安装

### 日志查看

应用会在控制台输出详细日志，包括:
- 服务启动信息
- API 调用状态
- 错误和警告信息

## 开发参考

- [语音合成 CosyVoice 文档](../../语音合成CosyVoice.md)
- [LLM 流式调用示例](../../llm_streaming.py)
- [Flask 官方文档](https://flask.palletsprojects.com/)
- [DeepSeek API 文档](https://platform.deepseek.com/api-docs/)
- [阿里云 DashScope 文档](https://help.aliyun.com/zh/dashscope/)

## 许可证

CardioAI 心血管疾病智能辅助系统 - 教育用途