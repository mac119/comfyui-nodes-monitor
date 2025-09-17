#!/usr/bin/env python3
"""
优化的节点执行时间图表
专门解决重叠和覆盖问题
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# 设置样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_optimized_chart():
    """创建优化的图表，避免重叠"""
    
    prompt_id = "e790cf94-ed05-48d9-b05e-770c1bc39b72"
    
    # 节点数据
    nodes = [
        "CLIP Text Encode",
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
    
    # 创建图表 - 使用更大的画布
    fig = plt.figure(figsize=(20, 12))
    
    # 创建3个子图，垂直排列
    gs = fig.add_gridspec(3, 1, height_ratios=[2, 2, 1], hspace=0.4)
    
    # 图表1: 执行时间柱状图
    ax1 = fig.add_subplot(gs[0])
    colors = plt.cm.Set3(np.linspace(0, 1, len(nodes)))
    bars = ax1.bar(range(len(nodes)), durations, color=colors, alpha=0.8, 
                   edgecolor='black', linewidth=0.5)
    
    ax1.set_xlabel('节点执行顺序', fontsize=14, fontweight='bold')
    ax1.set_ylabel('执行时间 (秒)', fontsize=14, fontweight='bold')
    ax1.set_title(f'节点执行时间分析 - Prompt ID: {prompt_id}', 
                  fontsize=16, fontweight='bold', pad=20)
    ax1.set_xticks(range(len(nodes)))
    ax1.set_xticklabels(nodes, rotation=45, ha='right', fontsize=12)
    ax1.grid(True, alpha=0.3, axis='y')
    
    # 添加数值标签 - 智能定位
    for i, (bar, duration) in enumerate(zip(bars, durations)):
        height = bar.get_height()
        if height > 1.0:  # 大值显示在柱子上方
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.3,
                    f'{duration:.2f}s', ha='center', va='bottom', 
                    fontsize=11, fontweight='bold', color='red')
        elif height > 0:  # 小值显示在柱子内部
            ax1.text(bar.get_x() + bar.get_width()/2., height/2,
                    f'{duration:.2f}s', ha='center', va='center', 
                    fontsize=10, fontweight='bold', color='white')
    
    # 图表2: 累积执行时间
    ax2 = fig.add_subplot(gs[1])
    cumulative_durations = np.cumsum(durations)
    ax2.plot(range(len(nodes)), cumulative_durations, 'o-', color='#2E86AB', 
             linewidth=4, markersize=10, markerfacecolor='#A23B72', 
             markeredgecolor='white', markeredgewidth=3)
    
    ax2.set_xlabel('节点执行顺序', fontsize=14, fontweight='bold')
    ax2.set_ylabel('累积执行时间 (秒)', fontsize=14, fontweight='bold')
    ax2.set_title('累积执行时间趋势', fontsize=16, fontweight='bold', pad=20)
    ax2.set_xticks(range(len(nodes)))
    ax2.set_xticklabels(nodes, rotation=45, ha='right', fontsize=12)
    ax2.grid(True, alpha=0.3)
    
    # 添加关键点标签 - 避免重叠
    key_points = [0, 4, 7, 8]  # 关键节点
    for i in key_points:
        if i < len(cumulative_durations):
            # 计算标签位置，避免重叠
            y_offset = 0.5 if i % 2 == 0 else -0.8
            ax2.annotate(f'{cumulative_durations[i]:.2f}s', 
                        xy=(i, cumulative_durations[i]), 
                        xytext=(i, cumulative_durations[i] + y_offset),
                        ha='center', va='bottom' if y_offset > 0 else 'top', 
                        fontsize=11, fontweight='bold',
                        bbox=dict(boxstyle="round,pad=0.3", facecolor='yellow', alpha=0.7),
                        arrowprops=dict(arrowstyle='->', color='red', alpha=0.7))
    
    # 图表3: 统计信息和性能分析
    ax3 = fig.add_subplot(gs[2])
    ax3.axis('off')
    
    # 计算统计信息
    total_duration = sum(durations)
    max_duration = max(durations)
    max_node = nodes[durations.index(max_duration)]
    avg_duration = total_duration / len(durations)
    
    # 创建两列布局
    left_text = f"""
    📊 性能统计
    
    总执行时间: {total_duration:.2f} 秒
    节点数量: {len(nodes)} 个
    平均执行时间: {avg_duration:.2f} 秒
    
    🔥 性能瓶颈
    最长执行时间: {max_duration:.2f} 秒
    瓶颈节点: {max_node}
    占比: {max_duration/total_duration*100:.1f}%
    """
    
    right_text = f"""
    ⚡ 优化建议
    
    前2个节点占比: {(max_duration + 3.57)/total_duration*100:.1f}%
    可优化时间: {max_duration + 3.57:.2f} 秒
    
    🎯 优化优先级
    1. KSampler (节省 {max_duration:.2f}s)
    2. Add_Template_Text (节省 3.57s)
    3. 其他节点优化收益有限
    """
    
    # 左侧统计信息
    ax3.text(0.05, 0.5, left_text, transform=ax3.transAxes, fontsize=12,
             verticalalignment='center', fontfamily='monospace',
             bbox=dict(boxstyle="round,pad=0.5", facecolor='#E3F2FD', 
                      edgecolor='#2196F3', linewidth=2))
    
    # 右侧优化建议
    ax3.text(0.55, 0.5, right_text, transform=ax3.transAxes, fontsize=12,
             verticalalignment='center', fontfamily='monospace',
             bbox=dict(boxstyle="round,pad=0.5", facecolor='#E8F5E8', 
                      edgecolor='#4CAF50', linewidth=2))
    
    # 保存图表
    chart_file = f"optimized_node_duration_{prompt_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(chart_file, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"📊 优化版图表已保存: {chart_file}")
    
    # 显示统计信息
    print(f"\n📈 性能分析结果:")
    print(f"   总执行时间: {total_duration:.2f} 秒")
    print(f"   最长执行时间: {max_duration:.2f} 秒 ({max_node})")
    print(f"   瓶颈占比: {max_duration/total_duration*100:.1f}%")
    print(f"   优化潜力: {max_duration + 3.57:.2f} 秒")
    
    plt.show()

if __name__ == "__main__":
    create_optimized_chart()





