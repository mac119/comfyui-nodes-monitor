# ComfyUI 增强版资源监控系统

## 🎯 **功能特性**

增强版监控系统提供了完整的日志记录功能，包含你要求的所有字段：

- ✅ **时间戳**: 精确到毫秒的时间记录
- ✅ **prompt_id**: 工作流唯一标识
- ✅ **节点编号**: 节点在工作流中的编号
- ✅ **节点名字**: 节点的显示名称
- ✅ **节点ID**: 节点的唯一标识
- ✅ **节点类型**: 节点的类型（如KSampler、VAEEncode等）
- ✅ **执行时间**: 节点执行耗时
- ✅ **资源使用**: CPU、内存、GPU使用情况
- ✅ **错误信息**: 节点执行失败时的错误详情

## 📁 **日志文件格式**

### 1. 文本日志文件 (.log)
```
2024-01-15 14:30:25 | INFO | START | prompt_123 | 5 | KSampler | KSampler | 0.0s | 0.0MB | 0.0MB | 0.0% | 0.0%
2024-01-15 14:30:28 | INFO | END | prompt_123 | 5 | KSampler | KSampler | SUCCESS | 3.24s | 23.45MB | 456.78MB | 82.3% | 89.1%
```

### 2. CSV数据文件 (.csv)
包含所有监控数据的结构化表格，便于数据分析：

| timestamp | prompt_id | node_id | node_type | node_name | start_time | end_time | duration | start_memory | end_memory | memory_delta | start_gpu_memory | end_gpu_memory | gpu_memory_delta | start_cpu_percent | end_cpu_percent | peak_cpu_percent | success | error_message |
|-----------|-----------|---------|-----------|-----------|------------|----------|----------|--------------|------------|--------------|------------------|----------------|------------------|------------------|----------------|------------------|---------|---------------|
| 2024-01-15T14:30:25.123456 | prompt_123 | 5 | KSampler | KSampler | 1705302625.123 | 1705302628.456 | 3.333 | 1024000000 | 1047345000 | 23345000 | 0 | 456780000 | 456780000 | 0.0 | 82.3 | 89.1 | true | |

### 3. JSON数据文件 (.json)
结构化的JSON格式，便于程序处理：

```json
{
  "prompt_123": {
    "prompt_id": "prompt_123",
    "total_nodes": 5,
    "successful_nodes": 4,
    "failed_nodes": 1,
    "total_duration": 15.67,
    "total_memory_delta": 123456789,
    "total_gpu_delta": 987654321,
    "nodes": {
      "5": {
        "type": "KSampler",
        "name": "KSampler",
        "duration": 3.24,
        "memory_delta": 23345000,
        "gpu_delta": 456780000,
        "success": true
      }
    }
  }
}
```

## 🚀 **使用方法**

### 1. 启动ComfyUI（自动启用监控）

```bash
# 直接运行，监控已自动集成
python main.py
```

启动后你会看到：
```
🔍 增强版资源监控已启用
📁 监控日志目录: monitoring_logs
📝 监控日志文件: monitoring_logs/comfyui_monitoring_20240115.log
📊 CSV日志文件: monitoring_logs/comfyui_monitoring_20240115.csv
```

### 2. 查看监控数据

#### 查看日志文件列表
```bash
python custom_nodes/log_viewer.py --action list
```

#### 查看CSV数据概览
```bash
python custom_nodes/log_viewer.py --action view
```

#### 分析节点性能
```bash
python custom_nodes/log_viewer.py --action analyze
```

#### 导出摘要报告
```bash
python custom_nodes/log_viewer.py --action export --output my_report.txt
```

## 📊 **监控数据示例**

### 控制台输出
```
🔍 开始监控节点: KSampler (KSampler) [ID: 5]
✅ 节点资源消耗 - KSampler (KSampler) [ID: 5]:
  执行时间: 3.24 秒
  内存变化: 23.45 MB
  GPU内存变化: 456.78 MB
  CPU使用率: 82.3%
  峰值CPU: 89.1%

🔍 开始监控节点: VAEEncode (VAEEncode) [ID: 6]
✅ 节点资源消耗 - VAEEncode (VAEEncode) [ID: 6]:
  执行时间: 0.15 秒
  内存变化: 5.67 MB
  GPU内存变化: 123.45 MB
  CPU使用率: 45.2%
  峰值CPU: 52.8%
```

### 日志文件内容
```
2024-01-15 14:30:25 | INFO | START | prompt_123 | 5 | KSampler | KSampler
2024-01-15 14:30:28 | INFO | END | prompt_123 | 5 | KSampler | KSampler | SUCCESS | 3.24s | 23.45MB | 456.78MB | 82.3% | 89.1%
2024-01-15 14:30:28 | INFO | START | prompt_123 | 6 | VAEEncode | VAEEncode
2024-01-15 14:30:28 | INFO | END | prompt_123 | 6 | VAEEncode | VAEEncode | SUCCESS | 0.15s | 5.67MB | 123.45MB | 45.2% | 52.8%
```

## 🔧 **配置选项**

### 自定义日志目录
```python
from custom_nodes.enhanced_monitor import get_enhanced_monitor

# 使用自定义日志目录
monitor = get_enhanced_monitor()
monitor.log_dir = "my_custom_logs"
```

### 导出数据
```python
from custom_nodes.enhanced_monitor import get_enhanced_monitor

monitor = get_enhanced_monitor()

# 导出特定工作流数据
json_file = monitor.export_to_json("prompt_123")

# 导出所有数据
json_file = monitor.export_to_json()
```

## 📈 **数据分析功能**

### 1. 性能分析
- 识别最耗时的节点
- 找出内存消耗最大的节点
- 分析GPU使用情况
- 计算成功率

### 2. 趋势分析
- 按时间分析性能变化
- 按节点类型分组统计
- 识别性能瓶颈

### 3. 错误分析
- 统计失败节点
- 分析错误原因
- 优化错误处理

## 🛠️ **高级用法**

### 自定义监控字段
```python
from custom_nodes.enhanced_monitor import NodeResourceData

# 可以扩展NodeResourceData类来添加自定义字段
class CustomNodeResourceData(NodeResourceData):
    custom_field: str = ""
```

### 实时监控
```python
from custom_nodes.enhanced_monitor import get_enhanced_monitor

monitor = get_enhanced_monitor()

# 获取实时数据
data = monitor.get_all_data()
print(f"当前有 {len(data)} 个工作流在监控中")
```

### 清理数据
```python
# 清理特定工作流数据
monitor.clear_data("prompt_123")

# 清理所有数据
monitor.clear_data()
```

## 📁 **文件结构**

```
monitoring_logs/
├── comfyui_monitoring_20240115.log          # 文本日志
├── comfyui_monitoring_20240115.csv          # CSV数据
├── comfyui_data_20240115_143025.json        # JSON数据
└── summary_20240115_143025.txt              # 摘要报告
```

## 🎯 **优势**

1. **完整记录**: 包含所有你要求的字段
2. **多种格式**: 支持文本、CSV、JSON格式
3. **实时监控**: 实时显示和记录
4. **数据分析**: 内置分析工具
5. **零侵入**: 不需要修改现有节点
6. **易于使用**: 简单的命令行工具

## 🚀 **开始使用**

1. **启动ComfyUI**: `python main.py`
2. **运行工作流**: 监控数据会自动记录
3. **查看日志**: 使用 `log_viewer.py` 工具
4. **分析数据**: 根据需要分析性能

现在你可以获得完整的节点资源监控数据，包含时间戳、prompt_id、节点编号、节点名字、节点ID等所有信息！🎉
