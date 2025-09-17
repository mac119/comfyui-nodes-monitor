#!/usr/bin/env python3
"""
简单的节点执行时间图表生成器
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

def create_simple_chart():
    """创建简单的节点执行时间图表"""
    
    # 从您的日志数据中提取的信息
    prompt_id = "e790cf94-ed05-48d9-b05e-770c1bc39b72"
    
    # 节点执行顺序和耗时
    nodes = [
        "CLIP Text Encode (Positive Prompt)",
        "ReferenceLatent", 
        "FluxGuidance",
        "ConditioningZeroOut",
        "KSampler",
        "VAE Decode",
        "Image Resize",
        "Add_Template_Text",
        "Display Any"
    ]
    
    durations = [0.13, 0.00, 0.00, 0.00, 10.78, 0.17, 0.05, 3.57, 0.00]
    
    # 创建图表
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    
    # 图表1: 执行时间柱状图
    bars = ax1.bar(range(len(nodes)), durations, color='skyblue', alpha=0.7)
    ax1.set_xlabel('节点执行顺序')
    ax1.set_ylabel('执行时间 (秒)')
    ax1.set_title(f'Prompt ID: {prompt_id} - 节点执行时间')
    ax1.set_xticks(range(len(nodes)))
    ax1.set_xticklabels(nodes, rotation=45, ha='right')
    
    # 在柱状图上添加数值标签
    for i, (bar, duration) in enumerate(zip(bars, durations)):
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                f'{duration:.2f}s', ha='center', va='bottom', fontsize=9)
    
    # 图表2: 累积执行时间
    cumulative_durations = np.cumsum(durations)
    ax2.plot(range(len(nodes)), cumulative_durations, 'o-', color='red', linewidth=2, markersize=8)
    ax2.set_xlabel('节点执行顺序')
    ax2.set_ylabel('累积执行时间 (秒)')
    ax2.set_title(f'Prompt ID: {prompt_id} - 累积执行时间')
    ax2.set_xticks(range(len(nodes)))
    ax2.set_xticklabels(nodes, rotation=45, ha='right')
    ax2.grid(True, alpha=0.3)
    
    # 在累积时间图上添加数值标签
    for i, (x, y) in enumerate(zip(range(len(nodes)), cumulative_durations)):
        ax2.text(x, y + 0.2, f'{y:.2f}s', ha='center', va='bottom', fontsize=9)
    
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
    
    # 显示图表
    plt.show()

if __name__ == "__main__":
    create_simple_chart()





