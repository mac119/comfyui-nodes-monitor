#!/usr/bin/env python3
"""
诊断ComfyUI监控系统问题
"""

import sys
import os
import traceback

def diagnose_monitoring():
    """诊断监控系统"""
    print("🔍 诊断ComfyUI监控系统...")
    
    # 1. 检查监控文件是否存在
    print("\n1. 检查监控文件...")
    required_files = [
        'custom_nodes/enhanced_monitor.py',
        'custom_nodes/enhanced_patch.py',
        'custom_nodes/log_viewer.py'
    ]
    
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} 存在")
        else:
            print(f"❌ {file} 不存在")
    
    # 2. 检查监控模块导入
    print("\n2. 检查监控模块导入...")
    try:
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        print("✅ enhanced_monitor 导入成功")
    except Exception as e:
        print(f"❌ enhanced_monitor 导入失败: {e}")
        traceback.print_exc()
        return False
    
    try:
        from custom_nodes.enhanced_patch import apply_patch
        print("✅ enhanced_patch 导入成功")
    except Exception as e:
        print(f"❌ enhanced_patch 导入失败: {e}")
        traceback.print_exc()
        return False
    
    # 3. 检查监控器初始化
    print("\n3. 检查监控器初始化...")
    try:
        monitor = get_enhanced_monitor()
        print("✅ 监控器初始化成功")
        print(f"   日志目录: {monitor.log_dir}")
        print(f"   监控状态: {'启用' if monitor.enabled else '禁用'}")
    except Exception as e:
        print(f"❌ 监控器初始化失败: {e}")
        traceback.print_exc()
        return False
    
    # 4. 检查补丁应用
    print("\n4. 检查补丁应用...")
    try:
        if apply_patch():
            print("✅ 补丁应用成功")
        else:
            print("❌ 补丁应用失败")
            return False
    except Exception as e:
        print(f"❌ 补丁应用异常: {e}")
        traceback.print_exc()
        return False
    
    # 5. 测试监控功能
    print("\n5. 测试监控功能...")
    try:
        monitor = get_enhanced_monitor()
        monitor.enable()
        
        # 测试模拟节点监控
        monitor.start_node_monitoring("test_node", "TestNode", "test_prompt", "TestNode")
        import time
        time.sleep(0.1)
        monitor.end_node_monitoring("test_node", success=True)
        
        print("✅ 监控功能测试成功")
        
        # 检查日志文件
        log_files = monitor.get_log_files()
        print(f"   日志文件: {log_files['log_file']}")
        print(f"   CSV文件: {log_files['csv_file']}")
        
        # 检查文件是否存在且有内容
        if os.path.exists(log_files['log_file']):
            size = os.path.getsize(log_files['log_file'])
            print(f"   日志文件大小: {size} 字节")
        else:
            print("❌ 日志文件不存在")
        
        if os.path.exists(log_files['csv_file']):
            size = os.path.getsize(log_files['csv_file'])
            print(f"   CSV文件大小: {size} 字节")
        else:
            print("❌ CSV文件不存在")
        
    except Exception as e:
        print(f"❌ 监控功能测试失败: {e}")
        traceback.print_exc()
        return False
    
    # 6. 检查ComfyUI执行引擎
    print("\n6. 检查ComfyUI执行引擎...")
    try:
        from execution import PromptExecutor
        print("✅ PromptExecutor 导入成功")
        
        # 检查是否已修补
        if hasattr(PromptExecutor, 'execute_node'):
            print("✅ execute_node 方法存在")
        else:
            print("❌ execute_node 方法不存在")
        
    except Exception as e:
        print(f"❌ ComfyUI执行引擎检查失败: {e}")
        traceback.print_exc()
        return False
    
    print("\n🎉 诊断完成！")
    return True

def fix_monitoring():
    """修复监控系统"""
    print("\n🔧 尝试修复监控系统...")
    
    try:
        # 重新应用补丁
        from custom_nodes.enhanced_patch import apply_patch, remove_patch
        
        # 先移除现有补丁
        remove_patch()
        print("✅ 移除现有补丁")
        
        # 重新应用补丁
        if apply_patch():
            print("✅ 重新应用补丁成功")
        else:
            print("❌ 重新应用补丁失败")
            return False
        
        # 启用监控
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        monitor = get_enhanced_monitor()
        monitor.enable()
        print("✅ 监控已启用")
        
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 ComfyUI监控系统诊断工具\n")
    
    # 诊断监控系统
    if diagnose_monitoring():
        print("\n✅ 监控系统正常")
    else:
        print("\n❌ 监控系统有问题")
        
        # 尝试修复
        if fix_monitoring():
            print("✅ 修复成功")
        else:
            print("❌ 修复失败")
    
    print("\n📋 建议:")
    print("1. 确保在ComfyUI根目录运行")
    print("2. 检查Python路径设置")
    print("3. 确保所有依赖包已安装")
    print("4. 重启ComfyUI")

if __name__ == "__main__":
    main()
