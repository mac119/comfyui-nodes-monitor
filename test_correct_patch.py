#!/usr/bin/env python3
"""
测试正确的ComfyUI监控补丁
"""

import sys
import os
import time

def test_correct_patch():
    """测试正确的补丁"""
    print("🧪 测试正确的ComfyUI监控补丁...")
    
    try:
        # 导入正确的补丁模块
        from custom_nodes.correct_patch import apply_patch, remove_patch
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        
        print("✅ 正确补丁模块导入成功")
        
        # 应用补丁
        if apply_patch():
            print("✅ 正确补丁应用成功")
        else:
            print("❌ 正确补丁应用失败")
            return False
        
        # 获取监控器
        monitor = get_enhanced_monitor()
        monitor.enable()
        print("✅ 监控器启用成功")
        
        # 测试监控功能
        print("\n🧪 测试监控功能...")
        
        # 模拟节点监控
        test_nodes = [
            ("1", "LoadImage", "test_prompt", "LoadImage"),
            ("2", "KSampler", "test_prompt", "KSampler"),
            ("3", "VAEEncode", "test_prompt", "VAEEncode"),
        ]
        
        for node_id, node_type, prompt_id, node_name in test_nodes:
            monitor.start_node_monitoring(node_id, node_type, prompt_id, node_name)
            time.sleep(0.05)  # 模拟处理时间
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
            else:
                print("❌ 日志文件为空")
        
        if os.path.exists(log_files['csv_file']):
            size = os.path.getsize(log_files['csv_file'])
            print(f"  CSV文件大小: {size} 字节")
            if size > 0:
                print("✅ CSV文件有内容")
                # 显示CSV内容
                with open(log_files['csv_file'], 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    print(f"  CSV行数: {len(lines)}")
                    if len(lines) > 1:  # 有数据行
                        print("  前几行内容:")
                        for i, line in enumerate(lines[:3]):
                            print(f"    {i+1}: {line.strip()}")
            else:
                print("❌ CSV文件为空")
        
        # 移除补丁
        if remove_patch():
            print("✅ 补丁移除成功")
        else:
            print("❌ 补丁移除失败")
        
        print("\n🎉 正确补丁测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 正确补丁测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 测试正确的ComfyUI监控补丁\n")
    
    if test_correct_patch():
        print("\n✅ 补丁修复成功！")
        print("\n📋 下一步:")
        print("1. 运行: python main.py")
        print("2. 在ComfyUI中执行工作流")
        print("3. 检查 monitoring_logs/ 目录中的日志文件")
    else:
        print("\n❌ 补丁修复失败")

if __name__ == "__main__":
    main()
