"""
CardioAI-心血管疾病智能辅助系统 - AI语音问答模块
Flask应用集成DeepSeek LLM和CosyVoice语音合成
"""

import os
import base64
import json
import logging
from datetime import datetime
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage

# 加载环境变量
ENV_PATH = r"D:\project\AI_coding\.env"
load_dotenv(dotenv_path=ENV_PATH)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化Flask应用
app = Flask(__name__)

# 检查必需的环境变量
def check_environment_variables():
    """检查必需的环境变量是否已设置"""
    required_vars = {
        'DEEPSEEK_API_KEY1': 'DeepSeek API密钥',
        'base_url1': 'DeepSeek API基础URL',
        'DASHSCOPE_API_KEY': '阿里云DashScope API密钥'
    }

    missing_vars = []
    for var_name, var_desc in required_vars.items():
        if not os.getenv(var_name):
            missing_vars.append(f"{var_name} ({var_desc})")

    if missing_vars:
        logger.warning(f"缺少环境变量: {', '.join(missing_vars)}")
        logger.warning("请在 .env 文件中设置这些变量")
        return False

    logger.info("所有必需的环境变量已加载")
    return True

# 初始化LLM (DeepSeek)
def initialize_llm():
    """初始化DeepSeek LLM"""
    try:
        from langchain_openai import ChatOpenAI

        llm = ChatOpenAI(
            base_url=os.getenv("base_url1"),
            api_key=os.getenv("DEEPSEEK_API_KEY1"),
            model="deepseek-chat",
            temperature=0.7,  # 适当提高温度以获得更自然的回答
            max_tokens=1000   # 限制回答长度
        )
        logger.info("DeepSeek LLM初始化成功")
        return llm
    except Exception as e:
        logger.error(f"初始化DeepSeek LLM失败: {e}")
        return None

# 初始化CosyVoice语音合成
def initialize_tts():
    """检查语音合成依赖"""
    try:
        import dashscope
        # 设置API密钥
        dashscope.api_key = os.getenv("DASHSCOPE_API_KEY")
        logger.info("CosyVoice语音合成初始化成功")
        return dashscope
    except ImportError as e:
        logger.error(f"导入dashscope失败: {e}")
        logger.error("请安装: pip install dashscope")
        return None
    except Exception as e:
        logger.error(f"初始化CosyVoice失败: {e}")
        return None

# 系统提示词 - 专业心血管健康顾问
SYSTEM_PROMPT = """你是一位专业的心血管健康顾问，拥有丰富的医学知识和临床经验。
请根据用户的问题，提供专业、准确、易懂的心血管健康建议。

回答要求：
1. 专业准确：基于医学事实和数据
2. 通俗易懂：用普通人能理解的语言解释
3. 实用建议：提供具体的健康建议和预防措施
4. 积极鼓励：给予患者积极的鼓励和支持
5. 风险提示：明确指出需要就医的情况

回答格式：
- 开头：简要总结问题
- 中间：详细解释和建议
- 结尾：鼓励和后续建议

注意：你的回答将被转换为语音，因此请使用自然的口语化表达。"""

def get_llm_response(llm, user_question):
    """获取LLM的回答"""
    try:
        # 构建消息列表：系统提示 + 用户问题
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_question)
        ]

        # 调用LLM
        response = llm.invoke(messages)

        # 提取回答内容
        if hasattr(response, 'content'):
            answer = response.content
        else:
            answer = str(response)

        logger.info(f"LLM回答生成成功，长度: {len(answer)} 字符")
        return answer.strip()

    except Exception as e:
        logger.error(f"获取LLM回答失败: {e}")
        return None

def text_to_speech(dashscope, text):
    """将文本转换为语音并返回Base64编码的音频"""
    try:
        from dashscope.audio.tts_v2 import SpeechSynthesizer, AudioFormat

        # 检查文本长度
        if len(text) > 2000:
            logger.warning(f"文本过长 ({len(text)}字符)，将截取前2000字符")
            text = text[:2000] + "（内容已截断）"

        # 创建语音合成器
        synthesizer = SpeechSynthesizer(
            model='cosyvoice-v2',
            voice='longxiaochun_v2'
        )

        # 同步调用语音合成
        response = synthesizer.call(
            text=text,
            audio_format=AudioFormat.MP3_22050HZ_MONO_256KBPS
        )

        if response.status_code == 200:
            # 获取音频数据
            audio_data = response.output.audio

            # 转换为Base64编码
            audio_base64 = base64.b64encode(audio_data).decode('utf-8')

            logger.info(f"语音合成成功，音频大小: {len(audio_data)} 字节")
            return audio_base64
        else:
            logger.error(f"语音合成失败: {response.message}")
            return None

    except ImportError as e:
        logger.error(f"导入dashscope模块失败: {e}")
        return None
    except Exception as e:
        logger.error(f"语音合成过程中出错: {e}")
        return None

@app.route('/')
def home():
    """主页：显示语音助手界面"""
    return render_template('voice_index.html')

@app.route('/api/ask', methods=['POST'])
def ask_question():
    """
    API接口：接收用户问题，返回LLM回答和语音
    期望的JSON输入格式：
    {
        "question": "心血管疾病有哪些早期症状？"
    }
    """
    try:
        # 检查请求数据
        if not request.is_json:
            return jsonify({
                'success': False,
                'error': '请求必须是JSON格式'
            }), 400

        data = request.get_json()

        # 验证输入
        if 'question' not in data or not data['question'].strip():
            return jsonify({
                'success': False,
                'error': '问题不能为空'
            }), 400

        user_question = data['question'].strip()
        logger.info(f"收到问题: {user_question[:100]}...")

        # 获取LLM回答
        llm_response = get_llm_response(app.config['llm'], user_question)
        if not llm_response:
            return jsonify({
                'success': False,
                'error': '生成回答失败'
            }), 500

        # 将回答转换为语音
        audio_base64 = None
        if app.config['dashscope']:
            audio_base64 = text_to_speech(app.config['dashscope'], llm_response)

        # 构建响应
        response_data = {
            'success': True,
            'question': user_question,
            'text_answer': llm_response,
            'audio_base64': audio_base64,
            'timestamp': datetime.now().isoformat(),
            'answer_length': len(llm_response),
            'has_audio': audio_base64 is not None
        }

        logger.info(f"问题处理完成，回答长度: {len(llm_response)}字符，语音生成: {audio_base64 is not None}")

        return jsonify(response_data)

    except Exception as e:
        logger.error(f"处理问题时出错: {e}")
        return jsonify({
            'success': False,
            'error': f'处理问题时出错: {str(e)}'
        }), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查端点"""
    return jsonify({
        'status': 'healthy',
        'service': 'CardioAI Voice Assistant',
        'llm_available': app.config['llm'] is not None,
        'tts_available': app.config['dashscope'] is not None,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/info', methods=['GET'])
def service_info():
    """服务信息端点"""
    return jsonify({
        'service': 'CardioAI 心血管健康语音助手',
        'version': '1.0.0',
        'features': [
            'DeepSeek LLM 问答',
            'CosyVoice 语音合成',
            '实时语音播放',
            '心血管健康咨询'
        ],
        'llm_model': 'deepseek-chat',
        'tts_model': 'cosyvoice-v2',
        'tts_voice': 'longxiaochun_v2',
        'max_question_length': 1000,
        'max_answer_length': 1000
    })

def main():
    """主函数：初始化并启动应用"""
    # 检查环境变量
    if not check_environment_variables():
        logger.warning("环境变量检查失败，部分功能可能不可用")

    # 初始化LLM
    llm = initialize_llm()
    if llm is None:
        logger.error("LLM初始化失败，问答功能将不可用")

    # 初始化语音合成
    dashscope = initialize_tts()
    if dashscope is None:
        logger.warning("语音合成初始化失败，语音功能将不可用")

    # 保存到应用配置
    app.config['llm'] = llm
    app.config['dashscope'] = dashscope

    # 启动Flask应用
    logger.info("启动CardioAI语音助手服务...")
    print("\n" + "="*60)
    print("CardioAI - 心血管健康语音助手")
    print("="*60)
    print(f"服务地址: http://127.0.0.1:5001")
    print(f"LLM状态: {'可用' if llm else '不可用'}")
    print(f"语音合成: {'可用' if dashscope else '不可用'}")
    print("="*60 + "\n")

    app.run(host='0.0.0.0', port=5001, debug=True)

if __name__ == '__main__':
    main()