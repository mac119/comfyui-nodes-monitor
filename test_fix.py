#!/usr/bin/env python3
"""
测试ComfyUI修复是否有效
"""

import sys
import os

def test_imports():
    """测试导入"""
    print("🧪 测试ComfyUI导入...")
    
    try:
        # 测试utils.extra_config导入
        import utils.extra_config
        print("✅ utils.extra_config 导入成功")
    except Exception as e:
        print(f"❌ utils.extra_config 导入失败: {e}")
        return False
    
    try:
        # 测试main模块导入
        import main
        print("✅ main 模块导入成功")
    except Exception as e:
        print(f"❌ main 模块导入失败: {e}")
        return False
    
    try:
        # 测试监控模块导入
        from custom_nodes.execution_engine_monitor import get_monitor
        from custom_nodes.execution_patch import apply_patch
        print("✅ 监控模块导入成功")
    except Exception as e:
        print(f"❌ 监控模块导入失败: {e}")
        return False
    
    return True

def test_monitoring():
    """测试监控功能"""
    print("\n🧪 测试监控功能...")
    
    try:
        from custom_nodes.execution_engine_monitor import get_monitor
        from custom_nodes.execution_patch import apply_patch
        
        # 测试应用补丁
        if apply_patch():
            print("✅ 执行引擎补丁应用成功")
        else:
            print("❌ 执行引擎补丁应用失败")
            return False
        
        # 测试启用监控
        monitor = get_monitor()
        monitor.enable()
        print("✅ 监控启用成功")
        
        # 测试模拟节点监控
        monitor.start_node_monitoring("test_node", "TestNode", "test_prompt")
        monitor.end_node_monitoring("test_node", success=True)
        print("✅ 节点监控测试成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 监控功能测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 测试ComfyUI修复...\n")
    
    # 测试导入
    imports_ok = test_imports()
    
    # 测试监控
    monitoring_ok = test_monitoring()
    
    print(f"\n📊 测试结果:")
    print(f"  导入测试: {'✅ 通过' if imports_ok else '❌ 失败'}")
    print(f"  监控测试: {'✅ 通过' if monitoring_ok else '❌ 失败'}")
    
    if imports_ok and monitoring_ok:
        print("\n🎉 所有测试通过！现在可以运行: python main.py")
    else:
        print("\n❌ 部分测试失败，请检查错误信息。")

if __name__ == "__main__":
    main()
