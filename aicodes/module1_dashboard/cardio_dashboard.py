"""
CardioAI-心血管疾病智能辅助系统 - 数据可视化模块
Streamlit仪表板用于心血管疾病数据的清洗、特征工程和交互式可视化
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
from pathlib import Path

# 设置页面配置
st.set_page_config(
    page_title="CardioAI - 心血管疾病数据分析仪表板",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 常量定义
DATA_PATH = r"D:\project\AI_coding\data\心血管疾病.xlsx"

# ==================== 数据加载和清洗函数 ====================
@st.cache_data
def load_and_preprocess_data():
    """
    加载Excel数据并进行预处理
    返回：清洗后的DataFrame
    """
    try:
        # 加载数据
        df = pd.read_excel(DATA_PATH)

        # 创建数据副本避免修改原始数据
        df_clean = df.copy()

        # 特征工程1: 将age(天)转换为年(age_years，四舍五入)
        df_clean['age_years'] = (df_clean['age'] / 365.25).round().astype(int)

        # 特征工程2: 计算BMI
        # BMI = weight / (height/100)^2
        df_clean['bmi'] = df_clean['weight'] / ((df_clean['height'] / 100) ** 2)
        df_clean['bmi'] = df_clean['bmi'].round(2)

        # 异常值处理1: 删除舒张压(ap_lo) >= 收缩压(ap_hi)的记录
        df_clean = df_clean[df_clean['ap_lo'] < df_clean['ap_hi']]

        # 异常值处理2: 删除血压极端异常值
        # 收缩压 ∈ [90, 250], 舒张压 ∈ [60, 150]
        df_clean = df_clean[
            (df_clean['ap_hi'] >= 90) & (df_clean['ap_hi'] <= 250) &
            (df_clean['ap_lo'] >= 60) & (df_clean['ap_lo'] <= 150)
        ]

        # 类别转换1: cholesterol数值转换为描述性字符串
        cholesterol_map = {
            1: '正常',
            2: '高于正常',
            3: '显著高于正常'
        }
        df_clean['cholesterol_str'] = df_clean['cholesterol'].map(cholesterol_map)

        # 类别转换2: gluc数值转换为描述性字符串
        gluc_map = {
            1: '正常',
            2: '高于正常',
            3: '显著高于正常'
        }
        df_clean['gluc_str'] = df_clean['gluc'].map(gluc_map)

        # 类别转换3: 创建bmi_category
        def categorize_bmi(bmi):
            if bmi < 18.5:
                return '偏瘦'
            elif 18.5 <= bmi < 24:
                return '正常'
            elif 24 <= bmi < 28:
                return '超重'
            else:  # bmi >= 28
                return '肥胖'

        df_clean['bmi_category'] = df_clean['bmi'].apply(categorize_bmi)

        # 类别转换4: gender转换为描述性字符串
        gender_map = {1: '女性', 2: '男性'}
        df_clean['gender_str'] = df_clean['gender'].map(gender_map)

        # 类别转换5: cardio转换为描述性字符串
        cardio_map = {0: '无心血管疾病', 1: '有心血管疾病'}
        df_clean['cardio_str'] = df_clean['cardio'].map(cardio_map)

        return df_clean

    except Exception as e:
        st.error(f"数据加载失败: {e}")
        return None

# ==================== 主应用 ====================
def main():
    # 应用标题
    st.title("❤️ CardioAI - 心血管疾病智能分析系统")
    st.markdown("### 数据可视化与探索分析仪表板")

    # 加载数据
    with st.spinner("正在加载和预处理数据..."):
        df = load_and_preprocess_data()

    if df is None:
        st.error("无法加载数据，请检查文件路径或数据格式")
        return

    # 显示数据基本信息
    st.sidebar.markdown("## 📊 数据概览")
    st.sidebar.info(f"总记录数: {len(df):,}")
    st.sidebar.info(f"清洗后保留率: {len(df)/70000*100:.1f}%")

    # ==================== 侧边栏筛选器 ====================
    st.sidebar.markdown("## 🔍 数据筛选")

    # age_years范围滑块
    min_age = int(df['age_years'].min())
    max_age = int(df['age_years'].max())
    age_range = st.sidebar.slider(
        "年龄范围 (岁)",
        min_value=min_age,
        max_value=max_age,
        value=(min_age, max_age)
    )

    # gender多选框筛选器
    gender_options = df['gender_str'].unique().tolist()
    selected_genders = st.sidebar.multiselect(
        "性别",
        options=gender_options,
        default=gender_options
    )

    # cardio多选框筛选器
    cardio_options = df['cardio_str'].unique().tolist()
    selected_cardio = st.sidebar.multiselect(
        "心血管疾病状态",
        options=cardio_options,
        default=cardio_options
    )

    # 应用筛选
    filtered_df = df[
        (df['age_years'] >= age_range[0]) & (df['age_years'] <= age_range[1]) &
        (df['gender_str'].isin(selected_genders)) &
        (df['cardio_str'].isin(selected_cardio))
    ]

    # ==================== 主页展示 ====================
    # 显示筛选后的统计信息
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="筛选后记录数",
            value=f"{len(filtered_df):,}",
            delta=f"{len(filtered_df)-len(df):,}" if len(filtered_df) != len(df) else None
        )

    with col2:
        # 计算心血管疾病总风险率
        if len(filtered_df) > 0:
            risk_rate = filtered_df['cardio'].mean() * 100
            st.metric(
                label="心血管疾病风险率",
                value=f"{risk_rate:.1f}%",
                delta=f"{(risk_rate - df['cardio'].mean()*100):.1f}%" if len(filtered_df) != len(df) else None
            )
        else:
            st.metric("心血管疾病风险率", "N/A")

    with col3:
        avg_age = filtered_df['age_years'].mean()
        st.metric(
            label="平均年龄",
            value=f"{avg_age:.1f}岁",
            delta=f"{(avg_age - df['age_years'].mean()):.1f}岁" if len(filtered_df) != len(df) else None
        )

    # ==================== 图表展示 ====================
    st.markdown("---")
    st.markdown("## 📈 数据可视化")

    if len(filtered_df) == 0:
        st.warning("没有符合筛选条件的数据，请调整筛选条件")
        return

    # 创建两列布局用于图表
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("### 年龄分布直方图 (按心血管疾病状态区分)")

        # 年龄分布直方图
        fig_age = px.histogram(
            filtered_df,
            x='age_years',
            color='cardio_str',
            nbins=30,
            title='年龄分布与心血管疾病关系',
            labels={
                'age_years': '年龄 (岁)',
                'count': '人数',
                'cardio_str': '心血管疾病状态'
            },
            color_discrete_map={
                '无心血管疾病': '#2E86AB',
                '有心血管疾病': '#A23B72'
            },
            barmode='overlay',
            opacity=0.7
        )

        fig_age.update_layout(
            xaxis_title="年龄 (岁)",
            yaxis_title="人数",
            legend_title="疾病状态",
            hovermode='x unified'
        )

        st.plotly_chart(fig_age, use_container_width=True)

    with col2:
        st.markdown("### BMI类别对心血管疾病影响的堆叠柱状图")

        # 创建BMI类别与心血管疾病的交叉表
        bmi_cardio_counts = pd.crosstab(
            filtered_df['bmi_category'],
            filtered_df['cardio_str'],
            normalize='index'  # 按行计算百分比
        ) * 100

        # 重置索引用于绘图
        bmi_cardio_df = bmi_cardio_counts.reset_index()
        bmi_cardio_df = pd.melt(
            bmi_cardio_df,
            id_vars=['bmi_category'],
            var_name='cardio_status',
            value_name='percentage'
        )

        # 堆叠柱状图
        fig_bmi = px.bar(
            bmi_cardio_df,
            x='bmi_category',
            y='percentage',
            color='cardio_status',
            title='BMI类别与心血管疾病关系 (%)',
            labels={
                'bmi_category': 'BMI类别',
                'percentage': '百分比 (%)',
                'cardio_status': '心血管疾病状态'
            },
            color_discrete_map={
                '无心血管疾病': '#2E86AB',
                '有心血管疾病': '#A23B72'
            },
            text='percentage',
            barmode='stack'
        )

        # 格式化文本显示
        fig_bmi.update_traces(
            texttemplate='%{text:.1f}%',
            textposition='inside'
        )

        fig_bmi.update_layout(
            xaxis_title="BMI类别",
            yaxis_title="百分比 (%)",
            legend_title="疾病状态",
            yaxis_range=[0, 100]
        )

        st.plotly_chart(fig_bmi, use_container_width=True)

    # ==================== 数据详情展示 ====================
    st.markdown("---")
    st.markdown("## 📋 数据详情")

    # 显示数据摘要
    with st.expander("查看清洗后的数据摘要", expanded=False):
        st.dataframe(
            filtered_df[
                ['age_years', 'gender_str', 'height', 'weight', 'bmi',
                 'bmi_category', 'ap_hi', 'ap_lo', 'cholesterol_str',
                 'gluc_str', 'cardio_str']
            ].head(100),
            use_container_width=True
        )

        # 显示列说明
        st.markdown("**列说明:**")
        col_info = {
            'age_years': '年龄 (岁)',
            'gender_str': '性别',
            'height': '身高 (cm)',
            'weight': '体重 (kg)',
            'bmi': '身体质量指数',
            'bmi_category': 'BMI类别',
            'ap_hi': '收缩压 (mmHg)',
            'ap_lo': '舒张压 (mmHg)',
            'cholesterol_str': '胆固醇水平',
            'gluc_str': '血糖水平',
            'cardio_str': '心血管疾病状态'
        }

        for col, desc in col_info.items():
            st.markdown(f"- **{col}**: {desc}")

    # ==================== 数据质量报告 ====================
    st.markdown("---")
    st.markdown("## 📊 数据质量报告")

    report_col1, report_col2, report_col3 = st.columns(3)

    with report_col1:
        # 原始数据统计
        st.markdown("**原始数据统计**")
        st.metric("总记录数", "70,000")
        st.metric("列数", "13")

    with report_col2:
        # 清洗后统计
        st.markdown("**清洗后统计**")
        st.metric("保留记录数", f"{len(df):,}")
        st.metric("数据保留率", f"{len(df)/70000*100:.1f}%")

    with report_col3:
        # 异常值处理统计
        st.markdown("**异常值处理**")

        # 计算各种异常值的数量
        total_dropped = 70000 - len(df)

        # 注意：这些是近似值，实际删除可能重叠
        st.metric("删除记录总数", f"{total_dropped:,}")
        st.metric("删除率", f"{total_dropped/70000*100:.1f}%")

# ==================== 运行应用 ====================
if __name__ == "__main__":
    main()