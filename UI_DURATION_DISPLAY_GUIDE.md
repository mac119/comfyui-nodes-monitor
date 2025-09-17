# ComfyUI Web UI 节点执行时间显示指南

## 📋 功能概述

这个功能在ComfyUI的Web UI界面上显示每个节点的执行时间，让您能够直观地看到每个节点的性能表现。

## 🚀 功能特点

- ✅ **实时显示**: 节点执行完成后立即显示执行时间
- ✅ **详细信息**: 显示节点类型、名称、执行时间等
- ✅ **错误处理**: 即使节点执行失败也会显示执行时间
- ✅ **无需修改**: 无需修改ComfyUI源代码
- ✅ **自动集成**: 自动集成到ComfyUI启动流程

## 📊 显示信息

每个节点执行完成后，会在Web UI上显示：

- **节点类型**: 节点的class_type
- **节点名称**: 节点的显示名称
- **执行时间**: 精确到毫秒的执行时间
- **执行状态**: 成功或失败

## 🔧 实现原理

### 1. 后端实现

- **文件**: `custom_nodes/ui_duration_enhanced.py`
- **方法**: Monkey Patching ComfyUI的execution.execute函数
- **数据**: 在executed消息中添加execution_time字段

### 2. 前端显示

- **消息类型**: `executed` 消息
- **新增字段**: 
  - `execution_time`: 执行时间（秒）
  - `execution_time_ms`: 执行时间（毫秒）
  - `node_type`: 节点类型
  - `node_name`: 节点名称

## 📝 使用方法

### 1. 启动ComfyUI

```bash
python main.py
```

启动时会看到：
```
⏱️  增强版UI节点执行时间显示已启用
```

### 2. 在Web UI中查看

1. 打开ComfyUI Web UI
2. 加载并执行工作流
3. 节点执行完成后，会在界面上显示执行时间

## 🔍 技术细节

### 消息格式

**executed消息**:
```json
{
  "node": "unique_id",
  "display_node": "display_node_id",
  "output": "output_data",
  "prompt_id": "prompt_id",
  "execution_time": 1.234,  // 执行时间（秒）
  "execution_time_ms": 1234,  // 执行时间（毫秒）
  "start_time": 1234567890.123,
  "end_time": 1234567891.357,
  "node_type": "KSampler",
  "node_name": "KSampler"
}
```

### 代码结构

```python
# 修补execution.execute函数
@functools.wraps(original_execute)
async def patched_execute(...):
    # 记录开始时间
    start_time = time.time()
    
    # 发送开始执行消息
    server.send_sync("node_executing", {...})
    
    try:
        # 执行原始函数
        result = await original_execute(...)
        
        # 计算执行时间
        duration = time.time() - start_time
        
        # 发送包含执行时间的executed消息
        server.send_sync("executed", {
            ...,
            "execution_time": duration,
            "execution_time_ms": int(duration * 1000)
        })
        
        return result
    except Exception as e:
        # 错误处理
        ...
```

## 🛠️ 自定义配置

### 修改显示格式

在 `custom_nodes/ui_duration_enhanced.py` 中修改消息格式：

```python
server.send_sync("executed", {
    "node": unique_id,
    "display_node": display_node_id,
    "output": result[2] if len(result) > 2 else None,
    "prompt_id": prompt_id,
    "execution_time": duration,
    "execution_time_ms": int(duration * 1000),
    "start_time": start_time,
    "end_time": end_time,
    "node_type": class_type,
    "node_name": node_name
}, server.client_id)
```

### 添加更多信息

可以在executed消息中添加更多信息，如：
- 内存使用情况
- CPU使用率
- GPU使用率
- 节点输入参数

## 🐛 故障排除

### 1. 时间不显示

**问题**: 节点执行完成后没有显示执行时间

**解决方案**:
1. 检查ComfyUI启动日志，确认看到"增强版UI节点执行时间显示已启用"
2. 检查浏览器控制台，查看是否有JavaScript错误
3. 确认WebSocket连接正常

### 2. 时间显示不准确

**问题**: 显示的执行时间与实际不符

**解决方案**:
1. 检查系统时间是否准确
2. 确认没有其他程序影响ComfyUI执行
3. 检查是否有多个监控系统冲突

### 3. 性能影响

**问题**: 启用时间显示后ComfyUI变慢

**解决方案**:
1. 时间计算开销很小，通常不会影响性能
2. 如果确实有影响，可以调整监控频率
3. 检查是否有其他监控系统同时运行

## 📈 性能优化

### 1. 减少消息频率

可以只对特定类型的节点显示时间：

```python
# 只对特定节点类型显示时间
if class_type in ['KSampler', 'VAEDecode', 'LoadImage']:
    server.send_sync("executed", {...})
```

### 2. 批量发送

可以将多个节点的执行时间批量发送：

```python
# 收集多个节点的执行时间
node_times = []
# ... 收集逻辑 ...
server.send_sync("batch_executed", {"nodes": node_times})
```

## 🔄 更新日志

- **v1.0**: 基础执行时间显示
- **v1.1**: 添加毫秒精度显示
- **v1.2**: 添加节点类型和名称显示
- **v1.3**: 添加错误处理

## 📞 支持

如果遇到问题，请检查：

1. ComfyUI版本兼容性
2. Python依赖包版本
3. 浏览器控制台错误信息
4. ComfyUI启动日志

## 🎯 总结

这个功能让您能够在ComfyUI的Web UI界面上直观地看到每个节点的执行时间，帮助您：

- **性能分析**: 识别执行时间最长的节点
- **优化工作流**: 针对性地优化慢节点
- **调试问题**: 快速定位性能瓶颈
- **监控系统**: 实时了解系统性能

现在启动ComfyUI，在Web UI上执行工作流，您就能看到每个节点的执行时间了！
