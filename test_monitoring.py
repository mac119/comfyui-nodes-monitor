#!/usr/bin/env python3
"""
测试ComfyUI资源监控系统
"""

import sys
import os

# 添加ComfyUI路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_monitoring_system():
    """测试监控系统"""
    print("🧪 测试ComfyUI资源监控系统...")
    
    try:
        # 测试导入监控模块
        from custom_nodes.execution_engine_monitor import get_monitor
        print("✅ 监控模块导入成功")
        
        # 测试获取监控器
        monitor = get_monitor()
        print("✅ 监控器获取成功")
        
        # 测试启用监控
        monitor.enable()
        print("✅ 监控启用成功")
        
        # 测试模拟节点监控
        monitor.start_node_monitoring("test_node", "TestNode", "test_prompt")
        print("✅ 节点监控开始成功")
        
        # 模拟一些处理时间
        import time
        time.sleep(0.1)
        
        # 结束监控
        monitor.end_node_monitoring("test_node", success=True)
        print("✅ 节点监控结束成功")
        
        # 测试获取数据
        data = monitor.get_all_data()
        print(f"✅ 监控数据获取成功: {len(data)} 个工作流")
        
        print("\n🎉 监控系统测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 监控系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_patch_system():
    """测试补丁系统"""
    print("\n🧪 测试执行引擎补丁系统...")
    
    try:
        from custom_nodes.execution_patch import apply_patch, remove_patch
        
        # 测试应用补丁
        if apply_patch():
            print("✅ 执行引擎补丁应用成功")
        else:
            print("❌ 执行引擎补丁应用失败")
            return False
        
        # 测试移除补丁
        if remove_patch():
            print("✅ 执行引擎补丁移除成功")
        else:
            print("❌ 执行引擎补丁移除失败")
            return False
        
        print("🎉 补丁系统测试通过！")
        return True
        
    except Exception as e:
        print(f"❌ 补丁系统测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 开始测试ComfyUI资源监控系统...\n")
    
    # 测试监控系统
    monitoring_ok = test_monitoring_system()
    
    # 测试补丁系统
    patch_ok = test_patch_system()
    
    print(f"\n📊 测试结果:")
    print(f"  监控系统: {'✅ 通过' if monitoring_ok else '❌ 失败'}")
    print(f"  补丁系统: {'✅ 通过' if patch_ok else '❌ 失败'}")
    
    if monitoring_ok and patch_ok:
        print("\n🎉 所有测试通过！监控系统可以正常使用。")
        print("\n📋 下一步:")
        print("1. 运行: python start_with_monitoring.py")
        print("2. 或者直接运行: python main.py")
        print("3. 查看监控输出")
    else:
        print("\n❌ 部分测试失败，请检查错误信息。")

if __name__ == "__main__":
    main()
