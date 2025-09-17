#!/usr/bin/env python3
"""
简洁清晰的节点执行时间图表
避免重叠，优化布局
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

# 设置中文字体和样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
plt.style.use('default')

def create_clean_chart():
    """创建简洁清晰的图表"""
    
    prompt_id = "e790cf94-ed05-48d9-b05e-770c1bc39b72"
    
    # 节点数据 - 简化节点名称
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
    
    # 创建2x2的子图布局
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 10))
    fig.suptitle(f'ComfyUI 节点执行时间分析 - Prompt ID: {prompt_id}', 
                 fontsize=16, fontweight='bold', y=0.95)
    
    # 图表1: 执行时间柱状图
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7', '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE']
    bars = ax1.bar(range(len(nodes)), durations, color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
    
    ax1.set_xlabel('节点执行顺序', fontsize=12)
    ax1.set_ylabel('执行时间 (秒)', fontsize=12)
    ax1.set_title('各节点执行时间', fontsize=14, fontweight='bold')
    ax1.set_xticks(range(len(nodes)))
    ax1.set_xticklabels(nodes, rotation=45, ha='right', fontsize=10)
    ax1.grid(True, alpha=0.3, axis='y')
    
    # 添加数值标签 - 智能定位避免重叠
    for i, (bar, duration) in enumerate(zip(bars, durations)):
        height = bar.get_height()
        if height > 0.5:  # 只对较大的值显示标签
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.2,
                    f'{duration:.2f}s', ha='center', va='bottom', fontsize=9, fontweight='bold')
        elif height > 0:  # 小值显示在柱子上方
            ax1.text(bar.get_x() + bar.get_width()/2., height + 0.05,
                    f'{duration:.2f}s', ha='center', va='bottom', fontsize=8)
    
    # 图表2: 累积执行时间
    cumulative_durations = np.cumsum(durations)
    ax2.plot(range(len(nodes)), cumulative_durations, 'o-', color='#2E86AB', 
             linewidth=3, markersize=8, markerfacecolor='#A23B72', markeredgecolor='white', markeredgewidth=2)
    
    ax2.set_xlabel('节点执行顺序', fontsize=12)
    ax2.set_ylabel('累积执行时间 (秒)', fontsize=12)
    ax2.set_title('累积执行时间趋势', fontsize=14, fontweight='bold')
    ax2.set_xticks(range(len(nodes)))
    ax2.set_xticklabels(nodes, rotation=45, ha='right', fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    # 添加关键点标签
    key_points = [0, 4, 7, 8]  # 关键节点索引
    for i in key_points:
        ax2.annotate(f'{cumulative_durations[i]:.2f}s', 
                    xy=(i, cumulative_durations[i]), 
                    xytext=(i, cumulative_durations[i] + 0.5),
                    ha='center', va='bottom', fontsize=9, fontweight='bold',
                    arrowprops=dict(arrowstyle='->', color='red', alpha=0.7))
    
    # 图表3: 执行时间分布饼图
    # 只显示执行时间大于0的节点
    non_zero_data = [(node, duration) for node, duration in zip(nodes, durations) if duration > 0]
    if non_zero_data:
        pie_nodes, pie_durations = zip(*non_zero_data)
        wedges, texts, autotexts = ax3.pie(pie_durations, labels=pie_nodes, autopct='%1.1f%%', 
                                          startangle=90, colors=colors[:len(pie_nodes)])
        ax3.set_title('执行时间分布', fontsize=14, fontweight='bold')
        
        # 美化百分比文字
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
    
    # 图表4: 性能统计表格
    ax4.axis('off')
    
    # 计算统计信息
    total_duration = sum(durations)
    max_duration = max(durations)
    max_node = nodes[durations.index(max_duration)]
    avg_duration = total_duration / len(durations)
    
    # 创建统计表格
    stats_text = f"""
    📊 性能统计
    
    总执行时间: {total_duration:.2f} 秒
    节点数量: {len(nodes)} 个
    平均执行时间: {avg_duration:.2f} 秒
    
    🔥 性能瓶颈
    最长执行时间: {max_duration:.2f} 秒
    瓶颈节点: {max_node}
    占比: {max_duration/total_duration*100:.1f}%
    
    ⚡ 优化潜力
    前2个节点占比: {(max_duration + 3.57)/total_duration*100:.1f}%
    可优化时间: {max_duration + 3.57:.2f} 秒
    """
    
    ax4.text(0.1, 0.5, stats_text, transform=ax4.transAxes, fontsize=11,
             verticalalignment='center', fontfamily='monospace',
             bbox=dict(boxstyle="round,pad=0.5", facecolor='#F8F9FA', 
                      edgecolor='#4ECDC4', linewidth=2))
    
    # 调整布局
    plt.tight_layout()
    
    # 保存图表
    chart_file = f"clean_node_duration_{prompt_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(chart_file, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"📊 简洁版图表已保存: {chart_file}")
    
    # 显示统计信息
    print(f"\n📈 性能分析:")
    print(f"   总执行时间: {total_duration:.2f} 秒")
    print(f"   最长执行时间: {max_duration:.2f} 秒 ({max_node})")
    print(f"   瓶颈占比: {max_duration/total_duration*100:.1f}%")
    print(f"   优化潜力: {max_duration + 3.57:.2f} 秒")
    
    plt.show()

if __name__ == "__main__":
    create_clean_chart()





