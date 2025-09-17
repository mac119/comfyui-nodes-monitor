#!/usr/bin/env python3
"""
ComfyUI 节点执行时间可视化工具
根据prompt_id绘制节点执行时间图表
"""

import re
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime
import pandas as pd
import numpy as np
from pathlib import Path
import argparse

def parse_log_file(log_file_path):
    """解析监控日志文件"""
    data = []
    
    with open(log_file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if '| END |' in line and '| SUCCESS |' in line:
                # 解析日志行
                parts = line.split('|')
                if len(parts) >= 10:
                    timestamp_str = parts[0].strip()
                    prompt_id = parts[2].strip()
                    node_id = parts[3].strip()
                    node_type = parts[4].strip()
                    node_name = parts[5].strip()
                    duration_str = parts[7].strip().replace('s', '')
                    
                    try:
                        # 解析时间戳
                        timestamp = datetime.strptime(timestamp_str, '%Y-%m-%d %H:%M:%S')
                        duration = float(duration_str)
                        
                        data.append({
                            'timestamp': timestamp,
                            'prompt_id': prompt_id,
                            'node_id': node_id,
                            'node_type': node_type,
                            'node_name': node_name,
                            'duration': duration
                        })
                    except ValueError as e:
                        print(f"解析行失败: {line.strip()}")
                        print(f"错误: {e}")
                        continue
    
    return data

def create_duration_chart(data, prompt_id, output_dir="charts"):
    """创建节点执行时间图表"""
    # 过滤指定prompt_id的数据
    filtered_data = [d for d in data if d['prompt_id'] == prompt_id]
    
    if not filtered_data:
        print(f"❌ 未找到prompt_id: {prompt_id} 的数据")
        return
    
    # 按时间排序
    filtered_data.sort(key=lambda x: x['timestamp'])
    
    # 创建图表
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(15, 10))
    
    # 准备数据
    node_names = [f"{d['node_name']}\n({d['node_type']})" for d in filtered_data]
    durations = [d['duration'] for d in filtered_data]
    timestamps = [d['timestamp'] for d in filtered_data]
    
    # 图表1: 执行时间柱状图
    bars = ax1.bar(range(len(node_names)), durations, color='skyblue', alpha=0.7)
    ax1.set_xlabel('节点执行顺序')
    ax1.set_ylabel('执行时间 (秒)')
    ax1.set_title(f'Prompt ID: {prompt_id} - 节点执行时间')
    ax1.set_xticks(range(len(node_names)))
    ax1.set_xticklabels(node_names, rotation=45, ha='right')
    
    # 在柱状图上添加数值标签
    for i, (bar, duration) in enumerate(zip(bars, durations)):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.01,
                f'{duration:.2f}s', ha='center', va='bottom', fontsize=8)
    
    # 图表2: 累积执行时间
    cumulative_durations = np.cumsum(durations)
    ax2.plot(range(len(node_names)), cumulative_durations, 'o-', color='red', linewidth=2, markersize=6)
    ax2.set_xlabel('节点执行顺序')
    ax2.set_ylabel('累积执行时间 (秒)')
    ax2.set_title(f'Prompt ID: {prompt_id} - 累积执行时间')
    ax2.set_xticks(range(len(node_names)))
    ax2.set_xticklabels(node_names, rotation=45, ha='right')
    ax2.grid(True, alpha=0.3)
    
    # 在累积时间图上添加数值标签
    for i, (x, y) in enumerate(zip(range(len(node_names)), cumulative_durations)):
        ax2.text(x, y + 0.1, f'{y:.2f}s', ha='center', va='bottom', fontsize=8)
    
    plt.tight_layout()
    
    # 保存图表
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    chart_file = output_dir / f"node_duration_{prompt_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"📊 图表已保存: {chart_file}")
    
    # 显示统计信息
    total_duration = sum(durations)
    max_duration = max(durations)
    max_node = filtered_data[durations.index(max_duration)]
    avg_duration = total_duration / len(durations)
    
    print(f"\n📈 统计信息:")
    print(f"   总执行时间: {total_duration:.2f} 秒")
    print(f"   节点数量: {len(filtered_data)}")
    print(f"   平均执行时间: {avg_duration:.2f} 秒")
    print(f"   最长执行时间: {max_duration:.2f} 秒 ({max_node['node_name']})")
    
    plt.show()

def create_timeline_chart(data, prompt_id, output_dir="charts"):
    """创建时间线图表"""
    filtered_data = [d for d in data if d['prompt_id'] == prompt_id]
    
    if not filtered_data:
        print(f"❌ 未找到prompt_id: {prompt_id} 的数据")
        return
    
    # 按时间排序
    filtered_data.sort(key=lambda x: x['timestamp'])
    
    # 创建时间线图表
    fig, ax = plt.subplots(figsize=(15, 8))
    
    # 准备数据
    node_names = [f"{d['node_name']}\n({d['node_type']})" for d in filtered_data]
    durations = [d['duration'] for d in filtered_data]
    start_times = [d['timestamp'] for d in filtered_data]
    
    # 计算每个节点的开始和结束时间
    end_times = []
    current_time = start_times[0]
    
    for i, duration in enumerate(durations):
        end_time = current_time + pd.Timedelta(seconds=duration)
        end_times.append(end_time)
        current_time = end_time
    
    # 绘制甘特图
    y_pos = range(len(node_names))
    
    for i, (start, end, duration) in enumerate(zip(start_times, end_times, durations)):
        # 计算相对时间（从第一个节点开始）
        relative_start = (start - start_times[0]).total_seconds()
        relative_duration = duration
        
        # 绘制条形图
        bar = ax.barh(i, relative_duration, left=relative_start, 
                     color=plt.cm.viridis(i/len(node_names)), alpha=0.7)
        
        # 添加时间标签
        ax.text(relative_start + relative_duration/2, i, f'{duration:.2f}s', 
               ha='center', va='center', fontsize=8, fontweight='bold')
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(node_names)
    ax.set_xlabel('执行时间 (秒)')
    ax.set_title(f'Prompt ID: {prompt_id} - 节点执行时间线')
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # 保存图表
    output_dir = Path(output_dir)
    output_dir.mkdir(exist_ok=True)
    
    chart_file = output_dir / f"node_timeline_{prompt_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"📊 时间线图表已保存: {chart_file}")
    
    plt.show()

def main():
    parser = argparse.ArgumentParser(description='ComfyUI节点执行时间可视化工具')
    parser.add_argument('--log-file', default='monitoring_logs/comfyui_monitoring_20250911.log',
                       help='监控日志文件路径')
    parser.add_argument('--prompt-id', required=True,
                       help='要分析的prompt_id')
    parser.add_argument('--output-dir', default='charts',
                       help='图表输出目录')
    parser.add_argument('--chart-type', choices=['duration', 'timeline', 'both'], default='both',
                       help='图表类型')
    
    args = parser.parse_args()
    
    print(f"🔍 分析日志文件: {args.log_file}")
    print(f"🎯 目标prompt_id: {args.prompt_id}")
    
    # 解析日志文件
    data = parse_log_file(args.log_file)
    print(f"📊 解析到 {len(data)} 条记录")
    
    # 获取所有prompt_id
    prompt_ids = list(set([d['prompt_id'] for d in data]))
    print(f"📋 找到 {len(prompt_ids)} 个prompt_id:")
    for pid in sorted(prompt_ids):
        count = len([d for d in data if d['prompt_id'] == pid])
        print(f"   - {pid}: {count} 个节点")
    
    if args.prompt_id not in prompt_ids:
        print(f"❌ 未找到prompt_id: {args.prompt_id}")
        print("可用的prompt_id:")
        for pid in sorted(prompt_ids):
            print(f"   - {pid}")
        return
    
    # 创建图表
    if args.chart_type in ['duration', 'both']:
        create_duration_chart(data, args.prompt_id, args.output_dir)
    
    if args.chart_type in ['timeline', 'both']:
        create_timeline_chart(data, args.prompt_id, args.output_dir)

if __name__ == "__main__":
    main()
