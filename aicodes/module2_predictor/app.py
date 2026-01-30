"""
CardioAI-心血管疾病智能辅助系统 - 预测API模块
Flask应用提供心血管疾病预测API
"""

from flask import Flask, request, jsonify, render_template
import joblib
import numpy as np
import pandas as pd
import os
import logging
from datetime import datetime

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 初始化Flask应用
app = Flask(__name__)

# 常量定义
MODEL_PATH = r"D:\project\AI_coding\aicodes\module2_predictor\cardio_predictor_model.pkl"

# 全局变量存储模型
model = None
feature_columns = None

def load_model():
    """
    加载保存的机器学习模型
    """
    global model, feature_columns

    try:
        if not os.path.exists(MODEL_PATH):
            logger.error(f"模型文件不存在: {MODEL_PATH}")
            return False

        model = joblib.load(MODEL_PATH)
        logger.info("模型加载成功!")

        # 获取模型期望的特征顺序
        # 注意：模型期望的特征是在训练时定义的
        # 包括：gender, height, weight, ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active, age_years, bmi

        # 定义API期望的输入特征（原始特征）
        # 原始输入：age, gender, height, weight, ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active
        # 模型需要：gender, height, weight, ap_hi, ap_lo, cholesterol, gluc, smoke, alco, active, age_years, bmi

        return True

    except Exception as e:
        logger.error(f"加载模型失败: {e}")
        return False

def preprocess_input(input_data):
    """
    预处理输入数据：将原始特征转换为模型期望的格式
    输入：包含11个原始特征的字典
    返回：包含12个特征的DataFrame（模型期望的格式）
    """
    try:
        # 提取原始特征
        age_days = float(input_data['age'])
        gender = float(input_data['gender'])
        height = float(input_data['height'])
        weight = float(input_data['weight'])
        ap_hi = float(input_data['ap_hi'])
        ap_lo = float(input_data['ap_lo'])
        cholesterol = float(input_data['cholesterol'])
        gluc = float(input_data['gluc'])
        smoke = float(input_data['smoke'])
        alco = float(input_data['alco'])
        active = float(input_data['active'])

        # 特征工程：与训练时相同的转换
        # 1. 将age(天)转换为年(age_years，四舍五入)
        age_years = int(round(age_days / 365.25))

        # 2. 计算BMI
        bmi = weight / ((height / 100) ** 2)
        bmi = round(bmi, 2)

        # 3. 创建模型期望的特征DataFrame
        # 注意：特征顺序必须与训练时一致
        features = pd.DataFrame([{
            'gender': gender,
            'height': height,
            'weight': weight,
            'ap_hi': ap_hi,
            'ap_lo': ap_lo,
            'cholesterol': cholesterol,
            'gluc': gluc,
            'smoke': smoke,
            'alco': alco,
            'active': active,
            'age_years': age_years,
            'bmi': bmi
        }])

        # 记录预处理后的特征
        logger.info(f"预处理后的特征:\n{features.to_dict('records')[0]}")

        return features

    except Exception as e:
        logger.error(f"预处理输入数据失败: {e}")
        raise ValueError(f"输入数据预处理失败: {e}")

@app.route('/')
def home():
    """
    主页：显示预测界面
    """
    return render_template('index.html')

@app.route('/predict_cardio', methods=['POST'])
def predict_cardio():
    """
    API接口：接收11个原始特征值，返回心血管疾病预测结果
    期望的JSON输入格式：
    {
        "age": 20228,          # 年龄（天数）
        "gender": 1,           # 性别（1:女, 2:男）
        "height": 156,         # 身高（cm）
        "weight": 85,          # 体重（kg）
        "ap_hi": 140,          # 收缩压（mmHg）
        "ap_lo": 90,           # 舒张压（mmHg）
        "cholesterol": 1,      # 胆固醇（1:正常, 2:高于正常, 3:显著高于正常）
        "gluc": 1,             # 血糖（1:正常, 2:高于正常, 3:显著高于正常）
        "smoke": 0,            # 是否吸烟（0:否, 1:是）
        "alco": 0,             # 是否饮酒（0:否, 1:是）
        "active": 1            # 是否运动（0:否, 1:是）
    }
    """
    try:
        # 检查模型是否加载
        if model is None:
            return jsonify({
                'error': '模型未加载',
                'success': False
            }), 500

        # 获取JSON数据
        data = request.get_json()

        # 验证输入数据
        if not data:
            return jsonify({
                'error': '未提供输入数据',
                'success': False
            }), 400

        # 检查必需的字段
        required_fields = [
            'age', 'gender', 'height', 'weight',
            'ap_hi', 'ap_lo', 'cholesterol', 'gluc',
            'smoke', 'alco', 'active'
        ]

        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return jsonify({
                'error': f'缺少必需的字段: {missing_fields}',
                'success': False
            }), 400

        logger.info(f"收到预测请求: {data}")

        # 预处理输入数据
        features_df = preprocess_input(data)

        # 进行预测
        prediction = model.predict(features_df)[0]
        probability = model.predict_proba(features_df)[0][1]  # 有疾病的概率

        # 准备响应
        response = {
            'success': True,
            'prediction': int(prediction),
            'probability': float(probability),
            'risk_level': '高风险' if probability > 0.7 else ('中风险' if probability > 0.3 else '低风险'),
            'interpretation': {
                'has_disease': bool(prediction),
                'disease_probability': float(probability),
                'recommendation': '建议咨询心血管专科医生' if prediction == 1 else '保持健康生活方式'
            },
            'input_features': {
                'age_years': int(features_df['age_years'].iloc[0]),
                'bmi': float(features_df['bmi'].iloc[0]),
                'bmi_category': '偏瘦' if features_df['bmi'].iloc[0] < 18.5 else
                               '正常' if features_df['bmi'].iloc[0] < 24 else
                               '超重' if features_df['bmi'].iloc[0] < 28 else '肥胖',
                'gender_str': '女性' if features_df['gender'].iloc[0] == 1 else '男性'
            }
        }

        logger.info(f"预测结果: {response}")

        return jsonify(response)

    except ValueError as e:
        logger.error(f"输入数据验证失败: {e}")
        return jsonify({
            'error': f'输入数据验证失败: {str(e)}',
            'success': False
        }), 400

    except Exception as e:
        logger.error(f"预测过程中出错: {e}")
        return jsonify({
            'error': f'预测过程中出错: {str(e)}',
            'success': False
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """
    健康检查端点
    """
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/features', methods=['GET'])
def get_feature_info():
    """
    获取特征信息端点
    """
    feature_info = {
        'required_features': [
            {'name': 'age', 'description': '年龄（天数）', 'example': 20228},
            {'name': 'gender', 'description': '性别（1:女性, 2:男性）', 'example': 1},
            {'name': 'height', 'description': '身高（厘米）', 'example': 156},
            {'name': 'weight', 'description': '体重（千克）', 'example': 85},
            {'name': 'ap_hi', 'description': '收缩压（mmHg）', 'example': 140},
            {'name': 'ap_lo', 'description': '舒张压（mmHg）', 'example': 90},
            {'name': 'cholesterol', 'description': '胆固醇水平（1:正常, 2:高于正常, 3:显著高于正常）', 'example': 1},
            {'name': 'gluc', 'description': '血糖水平（1:正常, 2:高于正常, 3:显著高于正常）', 'example': 1},
            {'name': 'smoke', 'description': '是否吸烟（0:否, 1:是）', 'example': 0},
            {'name': 'alco', 'description': '是否饮酒（0:否, 1:是）', 'example': 0},
            {'name': 'active', 'description': '是否运动（0:否, 1:是）', 'example': 1}
        ],
        'note': '所有特征值应为数值类型'
    }
    return jsonify(feature_info)

if __name__ == '__main__':
    # 加载模型
    logger.info("正在加载心血管疾病预测模型...")
    if load_model():
        logger.info("模型加载完成，启动Flask应用...")
        # 启动Flask应用
        app.run(host='0.0.0.0', port=5000, debug=True)
    else:
        logger.error("模型加载失败，应用无法启动")
        print("错误：模型加载失败！请先运行 train_and_save.py 训练模型。")