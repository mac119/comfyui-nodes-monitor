# ComfyUI 资源监控设置指南

## 🎯 **问题解决**

你遇到的错误 `No module named 'utils.extra_config'` 已经修复。现在有几种方式启动带监控的ComfyUI：

## ✅ **解决方案**

### 方案1: 使用集成脚本（推荐）

```bash
# 运行集成脚本
python simple_monitoring_integration.py

# 选择选项1集成监控
# 然后正常运行ComfyUI
python main.py
```

### 方案2: 使用启动器

```bash
# 使用启动器
python run_with_monitoring.py
```

### 方案3: 手动启动

```bash
# 1. 先启动ComfyUI
python main.py

# 2. 在另一个终端运行监控
python -c "
from custom_nodes.execution_engine_monitor import get_monitor
from custom_nodes.execution_patch import apply_patch
apply_patch()
get_monitor().enable()
print('监控已启用')
"
```

## 🔧 **修复的问题**

1. **utils模块问题**: 修复了 `utils/__init__.py` 文件
2. **路径问题**: 确保正确设置Python路径
3. **工作目录**: 确保在ComfyUI根目录运行

## 📊 **监控效果**

启动后，你会看到类似这样的输出：

```
🔍 开始监控节点: KSampler (ID: 5)
✅ 节点资源消耗 - KSampler (ID: 5):
  执行时间: 3.24 秒
  内存变化: 23.45 MB
  GPU内存变化: 456.78 MB
  CPU使用率: 82.3%
  峰值CPU: 89.1%
```

## 🚀 **快速开始**

1. **确保在ComfyUI根目录**:
   ```bash
   cd /Users/leoyhou/Documents/Documents/ComfyUI-0.3.46
   ```

2. **运行集成脚本**:
   ```bash
   python simple_monitoring_integration.py
   ```

3. **选择选项1集成监控**

4. **启动ComfyUI**:
   ```bash
   python main.py
   ```

5. **查看监控输出**: 监控数据会自动显示在控制台

## 🎯 **监控功能**

- ✅ **自动监控所有节点**: 无需修改任何现有节点
- ✅ **实时资源监控**: CPU、内存、GPU使用情况
- ✅ **详细执行信息**: 执行时间、资源变化
- ✅ **错误处理**: 即使节点执行失败也会记录资源使用
- ✅ **零侵入**: 完全兼容现有工作流

## 🔍 **API接口**

启动后可以通过以下API查看监控数据：

- `GET /monitor/status` - 监控状态
- `GET /monitor/data` - 所有监控数据
- `GET /monitor/summary` - 监控摘要

## ⚠️ **注意事项**

1. **首次运行**: 可能需要安装依赖包
2. **性能影响**: 监控会添加少量性能开销
3. **日志输出**: 监控结果会输出到控制台

## 🐛 **故障排除**

### 如果仍然有导入错误

```bash
# 检查Python路径
python -c "import sys; print(sys.path)"

# 检查utils模块
python -c "import utils.extra_config; print('OK')"
```

### 如果监控没有启用

```bash
# 手动测试监控
python test_monitoring.py
```

## 🎉 **总结**

现在你可以：

1. **监控任何开源节点** - 无需修改源代码
2. **实时查看资源使用** - CPU、内存、GPU
3. **优化工作流性能** - 识别瓶颈节点
4. **完全兼容现有工作流** - 零侵入式监控

开始使用吧！🚀
