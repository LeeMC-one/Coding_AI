import pandas as pd
import os

DATA_PATH = r"D:\project\AI_coding\data\心血管疾病.xlsx"

print(f"正在读取文件: {DATA_PATH}")
print(f"文件存在: {os.path.exists(DATA_PATH)}")

# 读取Excel文件
try:
    df = pd.read_excel(DATA_PATH)
    print(f"数据形状: {df.shape}")
    print("\n列名:")
    print(df.columns.tolist())
    print("\n数据类型:")
    print(df.dtypes)
    print("\n前5行数据:")
    print(df.head())
    print("\n基本统计信息:")
    print(df.describe())
except Exception as e:
    print(f"读取文件时出错: {e}")