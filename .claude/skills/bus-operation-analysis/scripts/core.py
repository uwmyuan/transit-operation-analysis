import pandas as pd
import os
import re

def load_data(file_path, header=0, sheet_name='sheet1'):
    """
    Load Excel or CSV data with standard error handling.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    ext = os.path.splitext(file_path)[1].lower()
    if ext in ['.xlsx', '.xls']:
        return pd.read_excel(file_path, header=header, sheet_name=sheet_name)
    elif ext == '.csv':
        try:
            return pd.read_csv(file_path, encoding='gbk')
        except:
            return pd.read_csv(file_path, encoding='utf-8')
    else:
        raise ValueError(f"不支持的文件格式: {ext}")

def fuzzy_map_columns(df, mapping):
    """
    Map DataFrame columns based on fuzzy matching patterns.
    mapping: { 'standard_name': [list of variations] }
    """
    new_columns = {}
    for standard, variations in mapping.items():
        found = False
        for col in df.columns:
            if col == standard or any(v.lower() in str(col).lower() for v in variations):
                new_columns[col] = standard
                found = True
                break
    return df.rename(columns=new_columns)

def ensure_datetime(df, columns):
    """
    Ensure specified columns are in datetime format.
    """
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors='coerce')
    return df

def get_output_path(input_path, suffix, ext='.xlsx'):
    """
    Generate an output path based on input path and suffix.
    """
    base, filename = os.path.split(input_path)
    name = os.path.splitext(filename)[0]
    return os.path.join(base, f"{name}_{suffix}{ext}")
