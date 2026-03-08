import pandas as pd
import core
import os

COLUMN_MAPPING = {
    '线路': ['line', 'route', '路线'],
    '车号': ['bus', 'vehicle', '车辆'],
    '开始时间': ['start', 'begin', '开始'],
    '结束时间': ['end', 'finish', '完成', '结束']
}

def analyze_efficiency(input_file, output_file=None, header=0):
    df = core.load_data(input_file, header=header)
    df = core.fuzzy_map_columns(df, COLUMN_MAPPING)
    df = core.ensure_datetime(df, ['开始时间', '结束时间'])
    
    results = []
    for line, group in df.groupby('线路'):
        for car, car_group in group.groupby('车号'):
            car_group = car_group.sort_values('开始时间')
            if len(car_group) < 1: continue
            
            work_span = (car_group['结束时间'].max() - car_group['开始时间'].min()).total_seconds()
            drive_time = (car_group['结束时间'] - car_group['开始时间']).dt.total_seconds().sum()
            wait_time = work_span - drive_time
            
            results.append({
                '线路': line,
                '车号': car,
                '总工作时长(s)': work_span,
                '待班时长(s)': wait_time,
                '待班占比(%)': round(wait_time / work_span * 100, 2) if work_span > 0 else 0
            })
            
    summary = pd.DataFrame(results)
    if output_file:
        summary.to_excel(output_file, index=False)
    return summary

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        in_file = sys.argv[1]
        out_file = sys.argv[2] if len(sys.argv) > 2 else core.get_output_path(in_file, "效率分析结果")
        analyze_efficiency(in_file, out_file)
