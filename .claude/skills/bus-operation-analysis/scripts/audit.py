import pandas as pd
import core
import os

COLUMN_MAPPING = {
    '司机': ['driver', 'worker', '驾驶员'],
    '线路': ['line', 'route', '路线'],
    '车号': ['bus', 'vehicle', '车辆'],
    '开始时间': ['start', 'begin', '开始'],
    '结束时间': ['end', 'finish', '完成', '结束'],
    '趟次': ['trip_type', 'type', '趟']
}

def audit_driver_hours(input_file, output_file=None, header=0):
    df = core.load_data(input_file, header=header)
    df = core.fuzzy_map_columns(df, COLUMN_MAPPING)
    df = core.ensure_datetime(df, ['开始时间', '结束时间'])
    
    # 计算每趟的时耗（秒）
    df['duration_s'] = (df['结束时间'] - df['开始时间']).dt.total_seconds()
    
    # 按司机和日期汇总
    df['日期'] = df['开始时间'].dt.date
    summary = df.groupby(['司机', '日期']).agg(
        总扶轮时长_小时=('duration_s', lambda x: x.sum() / 3600),
        运营时长_小时=('duration_s', lambda x: x[df.loc[x.index, '趟次'] == 1].sum() / 3600),
        空驶时长_小时=('duration_s', lambda x: x[df.loc[x.index, '趟次'] == 0].sum() / 3600),
        班次数=('趟次', 'count')
    ).reset_index()
    
    # 风险识别 (超过8小时)
    summary['疲劳风险'] = summary['总扶轮时长_小时'] > 8
    
    if output_file:
        summary.to_excel(output_file, index=False)
    return summary

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        in_file = sys.argv[1]
        out_file = sys.argv[2] if len(sys.argv) > 2 else core.get_output_path(in_file, "驾驶员审计结果")
        audit_driver_hours(in_file, out_file)
