import pandas as pd
import core
import os

COLUMN_MAPPING = {
    '线路': ['line', 'route', '路线'],
    '上车人数': ['pax', 'passengers', '人数', '刷卡', '客流'],
    '时间': ['time', 'date', '日期'],
    'GPS里程': ['distance', 'mileage', '里程', '公里']
}

def analyze_flow(input_file, output_file=None, header=0):
    df = core.load_data(input_file, header=header)
    df = core.fuzzy_map_columns(df, COLUMN_MAPPING)
    
    # 客流统计
    summary = df.groupby('线路').agg(
        总客流=('上车人数', 'sum'),
        总里程=('GPS里程', 'sum') if 'GPS里程' in df.columns else ('上车人数', 'count') # 降级为趟次统计
    ).reset_index()
    
    if 'GPS里程' in df.columns:
        summary['公里客流强度'] = (summary['总客流'] / summary['总里程']).round(2)
        summary.rename(columns={'总里程': '总运营里程(km)'}, inplace=True)
    else:
        summary.rename(columns={'总里程': '记录条数'}, inplace=True)
        
    if output_file:
        summary.to_excel(output_file, index=False)
    return summary

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        in_file = sys.argv[1]
        out_file = sys.argv[2] if len(sys.argv) > 2 else core.get_output_path(in_file, "客流分析结果")
        analyze_flow(in_file, out_file)
