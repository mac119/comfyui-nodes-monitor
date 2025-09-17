# ComfyUI 节点执行时间可视化指南

## 📋 功能概述

根据 `prompt_id` 把该ID下所有节点执行的耗时按照执行顺序画一个图，帮助您分析工作流的性能瓶颈。

## 🎯 工具文件

1. **`parse_and_visualize.py`** - 通用日志解析和可视化工具
2. **`simple_duration_chart.py`** - 简单图表生成器
3. **`visualize_node_duration.py`** - 完整功能可视化工具

## 🚀 使用方法

### 方法1: 使用通用工具

```bash
# 分析指定的prompt_id
python parse_and_visualize.py --log-file monitoring_logs/comfyui_monitoring_20250911.log --prompt-id e790cf94-ed05-48d9-b05e-770c1bc39b72

# 分析其他prompt_id
python parse_and_visualize.py --prompt-id YOUR_PROMPT_ID
```

### 方法2: 使用简单工具

```bash
# 直接运行，使用硬编码的数据
python simple_duration_chart.py
```

### 方法3: 使用完整工具

```bash
# 分析指定prompt_id
python visualize_node_duration.py --log-file monitoring_logs/comfyui_monitoring_20250911.log --prompt-id e790cf94-ed05-48d9-b05e-770c1bc39b72

# 创建时间线图表
python visualize_node_duration.py --chart-type timeline --prompt-id e790cf94-ed05-48d9-b05e-770c1bc39b72
```

## 📊 图表类型

### 1. 执行时间柱状图
- 显示每个节点的执行时间
- 按执行顺序排列
- 包含数值标签

### 2. 累积执行时间图
- 显示累积执行时间
- 帮助了解总体进度
- 包含数值标签

### 3. 执行时间分布饼图
- 显示各节点执行时间的占比
- 只显示执行时间大于0的节点

### 4. 时间线图表（甘特图）
- 显示节点执行的时间线
- 并行执行的可视化

## 📈 统计信息

工具会显示以下统计信息：

- **总执行时间**: 所有节点执行时间的总和
- **节点数量**: 执行的节点总数
- **平均执行时间**: 平均每个节点的执行时间
- **最长执行时间**: 最耗时节点的执行时间
- **最耗时的5个节点**: 按执行时间排序的前5个节点

## 🔍 示例分析

根据您提供的数据：

```
Prompt ID: e790cf94-ed05-48d9-b05e-770c1bc39b72
总执行时间: 14.70 秒
节点数量: 9
平均执行时间: 1.63 秒
最长执行时间: 10.78 秒 (KSampler)
```

**最耗时的5个节点:**
1. KSampler: 10.78s (73.3%)
2. Add_Template_Text: 3.57s (24.3%)
3. CLIP Text Encode (Positive Prompt): 0.13s (0.9%)
4. VAE Decode: 0.17s (1.2%)
5. Image Resize: 0.05s (0.3%)

## 🛠️ 自定义配置

### 修改图表样式

在代码中可以修改：

```python
# 修改颜色
colors = plt.cm.viridis(np.linspace(0, 1, len(nodes)))

# 修改图表大小
fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(16, 12))

# 修改DPI
plt.savefig(chart_file, dpi=300, bbox_inches='tight')
```

### 添加更多图表类型

可以添加：
- 热力图
- 散点图
- 箱线图
- 雷达图

## 📁 输出文件

图表会保存为PNG文件：

```
node_duration_e790cf94-ed05-48d9-b05e-770c1bc39b72_20250911_091234.png
```

文件名格式：`node_duration_{prompt_id}_{timestamp}.png`

## 🔧 故障排除

### 1. 找不到prompt_id

**错误**: `❌ 未找到prompt_id: xxx`

**解决**: 检查日志文件中是否存在该prompt_id

### 2. 解析失败

**错误**: 解析行失败

**解决**: 检查日志格式是否正确

### 3. 图表不显示

**错误**: 图表没有显示

**解决**: 确保安装了matplotlib: `pip install matplotlib`

## 📊 性能分析建议

### 1. 识别瓶颈
- 查看最长执行时间的节点
- 分析累积执行时间曲线

### 2. 优化建议
- 优先优化最耗时的节点
- 考虑并行化处理
- 检查是否有不必要的节点

### 3. 监控趋势
- 定期生成图表
- 比较不同prompt_id的性能
- 跟踪优化效果

## 🎯 总结

这个可视化工具帮助您：

- ✅ **直观分析**: 通过图表直观了解节点执行时间
- ✅ **识别瓶颈**: 快速找到最耗时的节点
- ✅ **性能优化**: 为优化提供数据支持
- ✅ **趋势监控**: 跟踪性能变化趋势

现在运行工具，生成您的节点执行时间图表吧！





