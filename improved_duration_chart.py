#!/usr/bin/env python3
"""
改进的节点执行时间图表生成器
优化布局，避免重叠和覆盖
"""

import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
import matplotlib.patches as mpatches

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_improved_chart():
    """创建改进的节点执行时间图表"""
    
    # 从您的日志数据中提取的信息
    prompt_id = "e790cf94-ed05-48d9-b05e-770c1bc39b72"
    
    # 节点执行顺序和耗时
    nodes = [
        "CLIP Text Encode\n(Positive Prompt)",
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
    
    # 创建图表 - 使用更大的画布和更好的布局
    fig = plt.figure(figsize=(18, 12))
    
    # 创建网格布局
    gs = fig.add_gridspec(3, 2, height_ratios=[2, 2, 1.5], width_ratios=[3, 1], 
                         hspace=0.3, wspace=0.2)
    
    # 图表1: 执行时间柱状图 (左上)
    ax1 = fig.add_subplot(gs[0, 0])
    colors = plt.cm.Set3(np.linspace(0, 1, len(nodes)))
    bars = ax1.bar(range(len(nodes)), durations, color=colors, alpha=0.8, edgecolor='black', linewidth=0.5)
    ax1.set_xlabel('节点执行顺序', fontsize=12, fontweight='bold')
    ax1.set_ylabel('执行时间 (秒)', fontsize=12, fontweight='bold')
    ax1.set_title(f'Prompt ID: {prompt_id}\n节点执行时间分析', fontsize=14, fontweight='bold', pad=20)
    ax1.set_xticks(range(len(nodes)))
    ax1.set_xticklabels(nodes, rotation=45, ha='right', fontsize=10)
    ax1.grid(True, alpha=0.3, axis='y')
    
    # 在柱状图上添加数值标签 - 优化位置避免重叠
    for i, (bar, duration) in enumerate(zip(bars, durations)):
        height = bar.get_height()
        if height > 0.1:  # 只对较大的值显示标签
            ax1.text(bar.get_x() + bar.get_width()/2., height + max(durations)*0.02,
                    f'{duration:.2f}s', ha='center', va='bottom', fontsize=9, fontweight='bold')
        else:
            ax1.text(bar.get_x() + bar.get_width()/2., height + max(durations)*0.01,
                    f'{duration:.2f}s', ha='center', va='bottom', fontsize=8)
    
    # 图表2: 累积执行时间 (左下)
    ax2 = fig.add_subplot(gs[1, 0])
    cumulative_durations = np.cumsum(durations)
    ax2.plot(range(len(nodes)), cumulative_durations, 'o-', color='#2E86AB', 
             linewidth=3, markersize=8, markerfacecolor='#A23B72', markeredgecolor='white', markeredgewidth=2)
    ax2.set_xlabel('节点执行顺序', fontsize=12, fontweight='bold')
    ax2.set_ylabel('累积执行时间 (秒)', fontsize=12, fontweight='bold')
    ax2.set_title('累积执行时间趋势', fontsize=12, fontweight='bold')
    ax2.set_xticks(range(len(nodes)))
    ax2.set_xticklabels(nodes, rotation=45, ha='right', fontsize=10)
    ax2.grid(True, alpha=0.3)
    
    # 在累积时间图上添加数值标签 - 优化位置
    for i, (x, y) in enumerate(zip(range(len(nodes)), cumulative_durations)):
        if i % 2 == 0:  # 只对偶数索引显示标签，避免重叠
            ax2.text(x, y + max(cumulative_durations)*0.02, f'{y:.2f}s', 
                    ha='center', va='bottom', fontsize=9, fontweight='bold',
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="white", alpha=0.8))
    
    # 图表3: 执行时间分布饼图 (右上)
    ax3 = fig.add_subplot(gs[0, 1])
    # 只显示执行时间大于0的节点
    non_zero_data = [(node, duration) for node, duration in zip(nodes, durations) if duration > 0]
    if non_zero_data:
        pie_nodes, pie_durations = zip(*non_zero_data)
        # 使用更好的颜色
        pie_colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        wedges, texts, autotexts = ax3.pie(pie_durations, labels=pie_nodes, autopct='%1.1f%%', 
                                          startangle=90, colors=pie_colors, textprops={'fontsize': 9})
        ax3.set_title('执行时间分布', fontsize=12, fontweight='bold')
        
        # 美化百分比文字
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontweight('bold')
            autotext.set_fontsize(10)
    
    # 图表4: 统计信息表格 (右下)
    ax4 = fig.add_subplot(gs[1, 1])
    ax4.axis('off')
    
    # 计算统计信息
    total_duration = sum(durations)
    max_duration = max(durations)
    max_node = nodes[durations.index(max_duration)]
    avg_duration = total_duration / len(durations)
    
    # 创建统计信息表格
    stats_data = [
        ['总执行时间', f'{total_duration:.2f} 秒'],
        ['节点数量', f'{len(nodes)} 个'],
        ['平均执行时间', f'{avg_duration:.2f} 秒'],
        ['最长执行时间', f'{max_duration:.2f} 秒'],
        ['最长节点', max_node.replace('\n', ' ')],
        ['', ''],
        ['最耗时节点 TOP3:', ''],
    ]
    
    # 添加前3个最耗时的节点
    sorted_data = sorted(zip(nodes, durations), key=lambda x: x[1], reverse=True)
    for i, (node, duration) in enumerate(sorted_data[:3]):
        stats_data.append([f'{i+1}. {node.replace(chr(10), " ")}', f'{duration:.2f}s'])
    
    # 创建表格
    table = ax4.table(cellText=stats_data, cellLoc='left', loc='center',
                     colWidths=[0.6, 0.4])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    
    # 美化表格
    for i in range(len(stats_data)):
        for j in range(2):
            cell = table[(i, j)]
            if i == 0:  # 标题行
                cell.set_facecolor('#4ECDC4')
                cell.set_text_props(weight='bold', color='white')
            elif i < 6:  # 统计信息行
                cell.set_facecolor('#F8F9FA')
            else:  # TOP3行
                cell.set_facecolor('#E3F2FD')
    
    # 图表5: 性能分析 (底部)
    ax5 = fig.add_subplot(gs[2, :])
    ax5.axis('off')
    
    # 性能分析文本
    analysis_text = f"""
    📊 性能分析报告 - Prompt ID: {prompt_id}
    
    🔍 关键发现:
    • KSampler 节点是主要性能瓶颈，占总执行时间的 {max_duration/total_duration*100:.1f}%
    • Add_Template_Text 节点是第二耗时节点，占 {(3.57/total_duration)*100:.1f}%
    • 前两个节点占总执行时间的 {(max_duration + 3.57)/total_duration*100:.1f}%
    
    💡 优化建议:
    • 优先优化 KSampler 节点 (可节省 {max_duration:.2f} 秒)
    • 考虑优化 Add_Template_Text 节点 (可节省 3.57 秒)
    • 其他节点执行时间较短，优化收益有限
    """
    
    ax5.text(0.05, 0.5, analysis_text, transform=ax5.transAxes, fontsize=11,
             verticalalignment='center', bbox=dict(boxstyle="round,pad=0.5", 
             facecolor='#F0F8FF', edgecolor='#4ECDC4', linewidth=2))
    
    # 保存图表
    chart_file = f"improved_node_duration_{prompt_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    plt.savefig(chart_file, dpi=300, bbox_inches='tight', facecolor='white')
    print(f"📊 改进版图表已保存: {chart_file}")
    
    plt.show()

if __name__ == "__main__":
    create_improved_chart()
