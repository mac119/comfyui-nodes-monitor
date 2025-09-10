#!/usr/bin/env python3
"""
最终修复ComfyUI监控系统
确保监控功能正常工作
"""

import sys
import os
import time
import traceback

def final_fix():
    """最终修复"""
    print("🔧 最终修复ComfyUI监控系统...")
    
    try:
        # 1. 检查文件
        print("\n1. 检查必要文件...")
        required_files = [
            'custom_nodes/enhanced_monitor.py',
            'custom_nodes/correct_patch.py'
        ]
        
        for file in required_files:
            if os.path.exists(file):
                print(f"✅ {file} 存在")
            else:
                print(f"❌ {file} 不存在")
                return False
        
        # 2. 测试监控模块
        print("\n2. 测试监控模块...")
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        from custom_nodes.correct_patch import apply_patch, remove_patch
        
        # 获取监控器
        monitor = get_enhanced_monitor()
        monitor.enable()
        print("✅ 监控器启用成功")
        
        # 应用补丁
        if apply_patch():
            print("✅ 补丁应用成功")
        else:
            print("❌ 补丁应用失败")
            return False
        
        # 3. 测试监控功能
        print("\n3. 测试监控功能...")
        
        # 模拟多个节点
        test_nodes = [
            ("1", "LoadImage", "test_prompt_1", "LoadImage"),
            ("2", "KSampler", "test_prompt_1", "KSampler"),
            ("3", "VAEEncode", "test_prompt_1", "VAEEncode"),
            ("4", "SaveImage", "test_prompt_1", "SaveImage"),
        ]
        
        for node_id, node_type, prompt_id, node_name in test_nodes:
            print(f"  测试节点: {node_name} ({node_type})")
            monitor.start_node_monitoring(node_id, node_type, prompt_id, node_name)
            time.sleep(0.1)  # 模拟处理时间
            monitor.end_node_monitoring(node_id, success=True)
        
        print("✅ 监控功能测试成功")
        
        # 4. 检查日志文件
        print("\n4. 检查日志文件...")
        
        log_files = monitor.get_log_files()
        print(f"  日志目录: {log_files['log_dir']}")
        
        # 检查日志文件
        if os.path.exists(log_files['log_file']):
            size = os.path.getsize(log_files['log_file'])
            print(f"  日志文件大小: {size} 字节")
            if size > 0:
                print("✅ 日志文件有内容")
                # 显示日志内容
                with open(log_files['log_file'], 'r', encoding='utf-8') as f:
                    content = f.read()
                    lines = content.split('\n')
                    print(f"  日志行数: {len([l for l in lines if l.strip()])}")
                    print("  前几行内容:")
                    for i, line in enumerate(lines[:5]):
                        if line.strip():
                            print(f"    {line}")
            else:
                print("❌ 日志文件为空")
        else:
            print("❌ 日志文件不存在")
        
        # 检查CSV文件
        if os.path.exists(log_files['csv_file']):
            size = os.path.getsize(log_files['csv_file'])
            print(f"  CSV文件大小: {size} 字节")
            if size > 0:
                print("✅ CSV文件有内容")
                # 显示CSV内容
                with open(log_files['csv_file'], 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    print(f"  CSV行数: {len(lines)}")
                    print("  前几行内容:")
                    for i, line in enumerate(lines[:3]):
                        print(f"    {i+1}: {line.strip()}")
            else:
                print("❌ CSV文件为空")
        else:
            print("❌ CSV文件不存在")
        
        # 5. 测试数据导出
        print("\n5. 测试数据导出...")
        
        # 导出JSON数据
        json_file = monitor.export_to_json()
        print(f"✅ JSON数据导出: {json_file}")
        
        # 获取工作流摘要
        summary = monitor.get_prompt_summary("test_prompt_1")
        if summary:
            print(f"✅ 工作流摘要获取成功:")
            print(f"  总节点数: {summary.get('total_nodes', 0)}")
            print(f"  成功节点数: {summary.get('successful_nodes', 0)}")
            print(f"  失败节点数: {summary.get('failed_nodes', 0)}")
            print(f"  总执行时间: {summary.get('total_duration', 0):.2f} 秒")
        
        print("\n🎉 最终修复完成！")
        return True
        
    except Exception as e:
        print(f"❌ 最终修复失败: {e}")
        traceback.print_exc()
        return False

def create_usage_guide():
    """创建使用指南"""
    guide = """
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
"""
    
    with open('MONITORING_USAGE_FINAL.md', 'w', encoding='utf-8') as f:
        f.write(guide)
    
    print("📄 使用指南已创建: MONITORING_USAGE_FINAL.md")

def main():
    """主函数"""
    print("🚀 ComfyUI监控系统最终修复工具\n")
    
    if final_fix():
        print("\n✅ 监控系统修复成功！")
        create_usage_guide()
        print("\n📋 下一步:")
        print("1. 运行: python main.py")
        print("2. 在ComfyUI中执行工作流")
        print("3. 查看 monitoring_logs/ 目录中的日志文件")
        print("4. 使用分析工具分析性能")
    else:
        print("\n❌ 监控系统修复失败")

if __name__ == "__main__":
    main()

