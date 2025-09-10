#!/usr/bin/env python3
"""
测试修复后的监控系统
"""

import sys
import os
import time

def test_fixed_monitoring():
    """测试修复后的监控系统"""
    print("🧪 测试修复后的监控系统...")
    
    try:
        # 添加路径
        sys.path.insert(0, os.getcwd())
        
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        from custom_nodes.correct_patch import apply_patch
        
        # 应用补丁
        if apply_patch():
            print("✅ 补丁应用成功")
        else:
            print("❌ 补丁应用失败")
            return False
        
        # 获取监控器
        monitor = get_enhanced_monitor()
        monitor.enable()
        print("✅ 监控器启用成功")
        
        # 测试监控功能
        print("\n🧪 测试监控功能...")
        
        # 模拟多个节点
        test_nodes = [
            ("1", "LoadImage", "test_prompt_fixed", "LoadImage"),
            ("2", "KSampler", "test_prompt_fixed", "KSampler"),
            ("3", "VAEEncode", "test_prompt_fixed", "VAEEncode"),
            ("4", "SaveImage", "test_prompt_fixed", "SaveImage"),
        ]
        
        for node_id, node_type, prompt_id, node_name in test_nodes:
            print(f"  执行节点: {node_name} ({node_type})")
            monitor.start_node_monitoring(node_id, node_type, prompt_id, node_name)
            time.sleep(0.1)  # 模拟处理时间
            monitor.end_node_monitoring(node_id, success=True)
        
        print("✅ 监控功能测试成功")
        
        # 检查日志文件
        log_files = monitor.get_log_files()
        print(f"\n📁 日志文件信息:")
        print(f"  日志目录: {log_files['log_dir']}")
        print(f"  日志文件: {log_files['log_file']}")
        print(f"  CSV文件: {log_files['csv_file']}")
        
        # 检查文件内容
        if os.path.exists(log_files['log_file']):
            size = os.path.getsize(log_files['log_file'])
            print(f"  日志文件大小: {size} 字节")
            if size > 0:
                print("✅ 日志文件有内容")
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
        
        if os.path.exists(log_files['csv_file']):
            size = os.path.getsize(log_files['csv_file'])
            print(f"  CSV文件大小: {size} 字节")
            if size > 0:
                print("✅ CSV文件有内容")
                with open(log_files['csv_file'], 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    print(f"  CSV行数: {len(lines)}")
                    print("  前几行内容:")
                    for i, line in enumerate(lines[:5]):
                        print(f"    {i+1}: {line.strip()}")
            else:
                print("❌ CSV文件为空")
        
        return True
        
    except Exception as e:
        print(f"❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 测试修复后的监控系统\n")
    
    if test_fixed_monitoring():
        print("\n🎉 修复后的监控系统测试成功！")
        print("\n📋 下一步:")
        print("1. 运行: python main.py")
        print("2. 在ComfyUI中执行工作流")
        print("3. 检查 monitoring_logs/ 目录中的日志文件")
    else:
        print("\n❌ 修复后的监控系统测试失败")

if __name__ == "__main__":
    main()
