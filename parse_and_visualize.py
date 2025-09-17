#!/usr/bin/env python3
"""
解析ComfyUI监控日志并生成可视化图表
"""

import re
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import argparse

def parse_log_line(line):
    """解析单行日志"""
    # 匹配格式: 2025-09-11 09:18:58 | INFO | END | e790cf94-ed05-48d9-b05e-770c1bc39b72 | 6 | CLIPTextEncode | CLIP Text Encode (Positive Prompt) | SUCCESS | 0.13s | ...
    pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) \| INFO \| END \| ([a-f0-9-]+) \| (\d+) \| ([^|]+) \| ([^|]+) \| SUCCESS \| ([\d.]+)s'
    
    match = re.match(pattern, line.strip())
    if match:
        timestamp_str, prompt_id, node_id, node_type, node_name, duration_str = match.groups()
        return {
            'timestamp': timestamp_str,
            'prompt_id': prompt_id,
            'node_id': node_id,
            'node_type': node_type.strip(),
            'node_name': node_name.strip(),
            'duration': float(duration_str)
        }
    return None

def parse_log_file(file_path):
    """解析整个日志文件"""
    data = []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            parsed = parse_log_line(line)
            if parsed:
                data.append(parsed)
    
    return data

def create_visualization(data, prompt_id):
    """创建可视化图表"""
    # 过滤指定prompt_id的数据
    filtered_data = [d for d in data if d['prompt_id'] == prompt_id]
    
    if not filtered_data:
        print(f"❌ 未找到prompt_id: {prompt_id} 的数据")
        return
    
    # 按时间排序
    filtered_data.sort(key=lambda x: x['timestamp'])
    
    # 准备数据
    nodes = [f"{d['node_name']}\n({d['node_type']})" for d in filtered_data]
    durations = [d['duration'] for d in filtered_data]
    
    # 创建图表
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(16, 12))
    
    # 图表1: 执行时间柱状图
    colors = plt.cm.viridis(np.linspace(0, 1, len(nodes)))
    bars = ax1.bar(range(len(nodes)), durations, color=colors, alpha=0.7)
    ax1.set_xlabel('节点执行顺序')
    ax1.set_ylabel('执行时间 (秒)')
    ax1.set_title(f'Prompt ID: {prompt_id} - 节点执行时间')
    ax1.set_xticks(range(len(nodes)))
    ax1.set_xticklabels(nodes, rotation=45, ha='right')
    
    # 在柱状图上添加数值标签
    for i, (bar, duration) in enumerate(zip(bars, durations)):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + max(durations)*0.01,
                f'{duration:.2f}s', ha='center', va='bottom', fontsize=8)
    
    # 图表2: 累积执行时间
    cumulative_durations = np.cumsum(durations)
    ax2.plot(range(len(nodes)), cumulative_durations, 'o-', color='red', linewidth=2, markersize=6)
    ax2.set_xlabel('节点执行顺序')
    ax2.set_ylabel('累积执行时间 (秒)')
    ax2.set_title(f'Prompt ID: {prompt_id} - 累积执行时间')
    ax2.set_xticks(range(len(nodes)))
    ax2.set_xticklabels(nodes, rotation=45, ha='right')
    ax2.grid(True, alpha=0.3)
    
    # 在累积时间图上添加数值标签
    for i, (x, y) in enumerate(zip(range(len(nodes)), cumulative_durations)):
        ax2.text(x, y + max(cumulative_durations)*0.02, f'{y:.2f}s', ha='center', va='bottom', fontsize=8)
    
    # 图表3: 执行时间分布饼图
    # 只显示执行时间大于0的节点
    non_zero_data = [(node, duration) for node, duration in zip(nodes, durations) if duration > 0]
    if non_zero_data:
        pie_nodes, pie_durations = zip(*non_zero_data)
        ax3.pie(pie_durations, labels=pie_nodes, autopct='%1.1f%%', startangle=90)
        ax3.set_title(f'Prompt ID: {prompt_id} - 执行时间分布')
    
    plt.tight_layout()
    
    # 保存图表
    chart_file = f"node_duration_{prompt_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(chart_file, dpi=300, bbox_inches='tight')
    print(f"📊 图表已保存: {chart_file}")
    
    # 显示统计信息
    total_duration = sum(durations)
    max_duration = max(durations)
    max_node = nodes[durations.index(max_duration)]
    avg_duration = total_duration / len(durations)
    
    print(f"\n📈 统计信息:")
    print(f"   总执行时间: {total_duration:.2f} 秒")
    print(f"   节点数量: {len(nodes)}")
    print(f"   平均执行时间: {avg_duration:.2f} 秒")
    print(f"   最长执行时间: {max_duration:.2f} 秒 ({max_node})")
    
    # 显示前5个最耗时的节点
    sorted_data = sorted(zip(nodes, durations), key=lambda x: x[1], reverse=True)
    print(f"\n🔝 最耗时的5个节点:")
    for i, (node, duration) in enumerate(sorted_data[:5]):
        print(f"   {i+1}. {node}: {duration:.2f}s")
    
    plt.show()

def main():
    parser = argparse.ArgumentParser(description='ComfyUI节点执行时间可视化工具')
    parser.add_argument('--log-file', default='monitoring_logs/comfyui_monitoring_20250911.log',
                       help='监控日志文件路径')
    parser.add_argument('--prompt-id', default='e790cf94-ed05-48d9-b05e-770c1bc39b72',
                       help='要分析的prompt_id')
    
    args = parser.parse_args()
    
    print(f"🔍 解析日志文件: {args.log_file}")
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
    
    # 创建可视化
    create_visualization(data, args.prompt_id)

if __name__ == "__main__":
    main()
