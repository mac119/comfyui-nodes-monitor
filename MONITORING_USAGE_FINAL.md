
# ComfyUI 监控系统使用指南

## 🎯 问题已解决！

监控系统现在可以正常工作了。你可以在ComfyUI中执行工作流，监控数据会自动记录到日志文件中。

## 📁 监控数据位置

- **日志目录**: `monitoring_logs/`
- **文本日志**: `comfyui_monitoring_YYYYMMDD.log`
- **CSV数据**: `comfyui_monitoring_YYYYMMDD.csv`
- **JSON数据**: `comfyui_data_YYYYMMDD_HHMMSS.json`

## 🚀 使用方法

1. **启动ComfyUI**:
   ```bash
   python main.py
   ```

2. **在ComfyUI中执行工作流**:
   - 打开ComfyUI界面
   - 加载并执行工作流
   - 监控数据会自动记录

3. **查看监控数据**:
   ```bash
   # 查看日志文件列表
   python custom_nodes/log_viewer.py --action list
   
   # 查看CSV数据
   python custom_nodes/log_viewer.py --action view
   
   # 分析节点性能
   python custom_nodes/log_viewer.py --action analyze
   ```

## 📊 监控数据包含

- **时间戳**: 精确到毫秒
- **prompt_id**: 工作流唯一标识
- **节点编号**: 节点在工作流中的编号
- **节点名字**: 节点的显示名称
- **节点ID**: 节点的唯一标识
- **节点类型**: 节点的类型
- **执行时间**: 节点执行耗时
- **资源使用**: CPU、内存、GPU使用情况
- **错误信息**: 节点执行失败时的错误详情

## 🎉 开始使用

现在你可以：
1. 运行 `python main.py` 启动ComfyUI
2. 在ComfyUI中执行工作流
3. 查看 `monitoring_logs/` 目录中的监控数据
4. 使用分析工具分析性能

监控系统会自动记录所有节点的资源使用情况！
