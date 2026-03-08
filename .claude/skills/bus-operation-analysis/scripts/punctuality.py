import pandas as pd
import core
import os

COLUMN_MAPPING = {
    '线路': ['line', 'route', '路线'],
    '车号': ['bus', 'vehicle', '车辆'],
    '趟次': ['trip_type', 'type', '趟'],
    '开始时间': ['start', 'actual', '实际发车'],
    '计划时间': ['plan', 'schedule', '计划发车']
}

def analyze_punctuality(input_file, output_file=None, header=0):
    df = core.load_data(input_file, header=header)
    df = core.fuzzy_map_columns(df, COLUMN_MAPPING)
    df = core.ensure_datetime(df, ['开始时间', '计划时间'])
    
    # 筛选运营记录 (趟次 == 1)
    if '趟次' in df.columns:
        df = df[df['趟次'] == 1].copy()
    
    # 计算准点率指标
    df['diff_seconds'] = (df['开始时间'] - df['计划时间']).dt.total_seconds()
    df['is_ontime'] = df['diff_seconds'].abs() <= 120  # ±120s
    
    summary = df.groupby('线路').agg(
        总趟次=('is_ontime', 'count'),
        准点趟次=('is_ontime', 'sum')
    ).reset_index()
    
    summary['准点率(%)'] = (summary['准点趟次'] / summary['总趟次'] * 100).round(2)
    
    if output_file:
        summary.to_excel(output_file, index=False)
        print(f"准点率分析结果已保存至: {output_file}")
    
    return summary

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        in_file = sys.argv[1]
        out_file = sys.argv[2] if len(sys.argv) > 2 else core.get_output_path(in_file, "准点率结果")
        analyze_punctuality(in_file, out_file)
