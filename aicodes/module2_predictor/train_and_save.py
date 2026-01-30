"""
CardioAI-心血管疾病智能辅助系统 - 模型训练模块
一次性脚本：训练XGBoost模型并保存完整的Pipeline
"""

import pandas as pd
import numpy as np
import joblib
import os
import warnings
warnings.filterwarnings('ignore')

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score
import xgboost as xgb

# 常量定义
DATA_PATH = r"D:\project\AI_coding\data\心血管疾病.xlsx"
MODEL_SAVE_PATH = r"D:\project\AI_coding\aicodes\module2_predictor\cardio_predictor_model.pkl"

def load_and_preprocess_data():
    """
    加载Excel数据并进行预处理（与模块1相同的清洗逻辑）
    返回：清洗后的DataFrame，用于模型训练
    """
    try:
        # 加载数据
        df = pd.read_excel(DATA_PATH)
        print(f"原始数据形状: {df.shape}")

        # 创建数据副本
        df_clean = df.copy()

        # 特征工程1: 将age(天)转换为年(age_years，四舍五入)
        df_clean['age_years'] = (df_clean['age'] / 365.25).round().astype(int)

        # 特征工程2: 计算BMI
        df_clean['bmi'] = df_clean['weight'] / ((df_clean['height'] / 100) ** 2)
        df_clean['bmi'] = df_clean['bmi'].round(2)

        # 异常值处理1: 删除舒张压(ap_lo) >= 收缩压(ap_hi)的记录
        initial_count = len(df_clean)
        df_clean = df_clean[df_clean['ap_lo'] < df_clean['ap_hi']]
        print(f"删除舒张压>=收缩压的记录: {initial_count - len(df_clean)} 条")

        # 异常值处理2: 删除血压极端异常值
        initial_count = len(df_clean)
        df_clean = df_clean[
            (df_clean['ap_hi'] >= 90) & (df_clean['ap_hi'] <= 250) &
            (df_clean['ap_lo'] >= 60) & (df_clean['ap_lo'] <= 150)
        ]
        print(f"删除血压异常值记录: {initial_count - len(df_clean)} 条")

        # 删除id和原始age字段（根据要求）
        if 'id' in df_clean.columns:
            df_clean = df_clean.drop('id', axis=1)
        if 'age' in df_clean.columns:
            df_clean = df_clean.drop('age', axis=1)

        print(f"清洗后数据形状: {df_clean.shape}")
        return df_clean

    except Exception as e:
        print(f"数据加载失败: {e}")
        return None

def prepare_features_and_target(df):
    """
    准备特征和目标变量
    返回：特征DataFrame和目标Series
    """
    # 特征列：使用清洗后的特征
    # 注意：我们保留了原始数值特征，让Pipeline处理编码
    feature_columns = [
        'gender', 'height', 'weight', 'ap_hi', 'ap_lo',
        'cholesterol', 'gluc', 'smoke', 'alco', 'active',
        'age_years', 'bmi'  # bmi是计算出来的特征
    ]

    # 确保所有特征列都存在
    missing_cols = [col for col in feature_columns if col not in df.columns]
    if missing_cols:
        print(f"警告：缺少列: {missing_cols}")
        # 移除不存在的列
        feature_columns = [col for col in feature_columns if col in df.columns]

    X = df[feature_columns]
    y = df['cardio']

    print(f"特征形状: {X.shape}")
    print(f"目标变量分布:\n{y.value_counts(normalize=True)}")

    return X, y, feature_columns

def build_pipeline(feature_columns):
    """
    构建包含预处理和分类器的完整Pipeline
    """
    # 定义数值特征和分类特征
    numeric_features = ['height', 'weight', 'ap_hi', 'ap_lo', 'age_years', 'bmi']
    categorical_features = ['gender', 'cholesterol', 'gluc', 'smoke', 'alco', 'active']

    # 确保特征列表正确
    numeric_features = [feat for feat in numeric_features if feat in feature_columns]
    categorical_features = [feat for feat in categorical_features if feat in feature_columns]

    print(f"数值特征 ({len(numeric_features)}): {numeric_features}")
    print(f"分类特征 ({len(categorical_features)}): {categorical_features}")

    # 创建列转换器
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(drop='first', sparse_output=False), categorical_features)
        ]
    )

    # 创建完整的Pipeline
    pipeline = Pipeline([
        ('preprocessor', preprocessor),
        ('classifier', xgb.XGBClassifier(
            n_estimators=100,
            max_depth=5,
            learning_rate=0.1,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            n_jobs=-1,
            eval_metric='logloss'
        ))
    ])

    return pipeline

def train_and_evaluate(pipeline, X_train, X_test, y_train, y_test):
    """
    训练模型并评估性能
    """
    print("\n开始训练模型...")
    pipeline.fit(X_train, y_train)

    print("\n模型评估:")
    # 训练集性能
    y_train_pred = pipeline.predict(X_train)
    y_train_prob = pipeline.predict_proba(X_train)[:, 1]

    # 测试集性能
    y_test_pred = pipeline.predict(X_test)
    y_test_prob = pipeline.predict_proba(X_test)[:, 1]

    print("\n训练集性能:")
    print(f"准确率: {(y_train_pred == y_train).mean():.4f}")
    print(f"AUC: {roc_auc_score(y_train, y_train_prob):.4f}")

    print("\n测试集性能:")
    print(f"准确率: {(y_test_pred == y_test).mean():.4f}")
    print(f"AUC: {roc_auc_score(y_test, y_test_prob):.4f}")

    print("\n分类报告:")
    print(classification_report(y_test, y_test_pred, target_names=['无疾病', '有疾病']))

    print("\n混淆矩阵:")
    print(confusion_matrix(y_test, y_test_pred))

    return pipeline

def main():
    """
    主函数：执行完整的训练流程
    """
    print("=" * 60)
    print("CardioAI - 心血管疾病预测模型训练")
    print("=" * 60)

    # 1. 加载和预处理数据
    print("\n步骤1: 加载和预处理数据")
    df = load_and_preprocess_data()
    if df is None:
        return

    # 2. 准备特征和目标
    print("\n步骤2: 准备特征和目标变量")
    X, y, feature_columns = prepare_features_and_target(df)

    # 3. 划分训练集和测试集
    print("\n步骤3: 划分训练集和测试集")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    print(f"训练集大小: {X_train.shape}")
    print(f"测试集大小: {X_test.shape}")

    # 4. 构建Pipeline
    print("\n步骤4: 构建预处理和分类Pipeline")
    pipeline = build_pipeline(feature_columns)

    # 5. 训练和评估模型
    print("\n步骤5: 训练和评估模型")
    trained_pipeline = train_and_evaluate(pipeline, X_train, X_test, y_train, y_test)

    # 6. 保存模型
    print("\n步骤6: 保存模型")
    try:
        joblib.dump(trained_pipeline, MODEL_SAVE_PATH)
        print(f"模型已保存到: {MODEL_SAVE_PATH}")

        # 验证模型可以加载
        loaded_model = joblib.load(MODEL_SAVE_PATH)
        print("模型加载验证成功!")

        # 显示模型信息
        print("\n保存的Pipeline包含以下步骤:")
        for step_name, step in loaded_model.named_steps.items():
            print(f"  - {step_name}: {type(step).__name__}")

    except Exception as e:
        print(f"保存模型时出错: {e}")

    print("\n" + "=" * 60)
    print("模型训练完成!")
    print("=" * 60)

    # 7. 提供使用示例
    print("\n使用说明:")
    print("1. 要使用保存的模型进行预测，请运行:")
    print("   from module2_predictor.app import predict_single")
    print("   或启动Flask应用: python app.py")
    print("\n2. 模型文件位置:", MODEL_SAVE_PATH)
    print("\n3. 输入特征顺序:", feature_columns)

if __name__ == "__main__":
    main()