#!/usr/bin/env python3
"""
测试增强版ComfyUI资源监控系统
"""

import sys
import os
import time

def test_enhanced_monitoring():
    """测试增强版监控系统"""
    print("🧪 测试增强版ComfyUI资源监控系统...")
    
    try:
        # 导入增强版监控模块
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        from custom_nodes.enhanced_patch import apply_patch
        
        print("✅ 增强版监控模块导入成功")
        
        # 测试获取监控器
        monitor = get_enhanced_monitor()
        print("✅ 增强版监控器获取成功")
        
        # 测试启用监控
        monitor.enable()
        print("✅ 增强版监控启用成功")
        
        # 测试模拟节点监控
        print("\n🔍 测试节点监控...")
        
        # 模拟多个节点
        test_nodes = [
            ("node_1", "KSampler", "prompt_123", "KSampler"),
            ("node_2", "VAEEncode", "prompt_123", "VAEEncode"),
            ("node_3", "LoadImage", "prompt_123", "LoadImage"),
        ]
        
        for node_id, node_type, prompt_id, node_name in test_nodes:
            # 开始监控
            monitor.start_node_monitoring(node_id, node_type, prompt_id, node_name)
            
            # 模拟处理时间
            time.sleep(0.1)
            
            # 结束监控
            monitor.end_node_monitoring(node_id, success=True)
        
        # 测试失败节点
        monitor.start_node_monitoring("node_fail", "TestNode", "prompt_123", "TestNode")
        time.sleep(0.05)
        monitor.end_node_monitoring("node_fail", success=False, error_message="Test error")
        
        print("✅ 节点监控测试成功")
        
        # 测试获取数据
        data = monitor.get_all_data()
        print(f"✅ 监控数据获取成功: {len(data)} 个工作流")
        
        # 测试导出功能
        json_file = monitor.export_to_json()
        print(f"✅ JSON导出成功: {json_file}")
        
        # 显示日志文件信息
        log_files = monitor.get_log_files()
        print(f"✅ 日志文件信息:")
        for key, path in log_files.items():
            print(f"  {key}: {path}")
        
        print("\n🎉 增强版监控系统测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 增强版监控系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_patch_system():
    """测试增强版补丁系统"""
    print("\n🧪 测试增强版执行引擎补丁系统...")
    
    try:
        from custom_nodes.enhanced_patch import apply_patch, remove_patch
        
        # 测试应用补丁
        if apply_patch():
            print("✅ 增强版执行引擎补丁应用成功")
        else:
            print("❌ 增强版执行引擎补丁应用失败")
            return False
        
        # 测试移除补丁
        if remove_patch():
            print("✅ 增强版执行引擎补丁移除成功")
        else:
            print("❌ 增强版执行引擎补丁移除失败")
            return False
        
        print("🎉 增强版补丁系统测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 增强版补丁系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_log_viewer():
    """测试日志查看器"""
    print("\n🧪 测试日志查看器...")
    
    try:
        from custom_nodes.log_viewer import LogViewer
        
        viewer = LogViewer()
        
        # 测试列出日志文件
        log_files, csv_files, json_files = viewer.list_log_files()
        print("✅ 日志文件列表获取成功")
        
        # 如果有CSV文件，测试查看数据
        if csv_files:
            viewer.view_csv_data()
            print("✅ CSV数据查看成功")
        
        print("🎉 日志查看器测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 日志查看器测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试增强版ComfyUI资源监控系统...\n")
    
    # 测试监控系统
    monitoring_ok = test_enhanced_monitoring()
    
    # 测试补丁系统
    patch_ok = test_patch_system()
    
    # 测试日志查看器
    viewer_ok = test_log_viewer()
    
    print(f"\n📊 测试结果:")
    print(f"  增强版监控系统: {'✅ 通过' if monitoring_ok else '❌ 失败'}")
    print(f"  增强版补丁系统: {'✅ 通过' if patch_ok else '❌ 失败'}")
    print(f"  日志查看器: {'✅ 通过' if viewer_ok else '❌ 失败'}")
    
    if monitoring_ok and patch_ok and viewer_ok:
        print("\n🎉 所有测试通过！增强版监控系统可以正常使用。")
        print("\n📋 下一步:")
        print("1. 运行: python main.py")
        print("2. 查看监控输出和日志文件")
        print("3. 使用: python custom_nodes/log_viewer.py --action list")
    else:
        print("\n❌ 部分测试失败，请检查错误信息。")

if __name__ == "__main__":
    main()
