#!/usr/bin/env python3
"""
诊断UI节点执行时间显示功能
"""

import sys
import os
import traceback

def diagnose_ui_duration():
    """诊断UI执行时间显示功能"""
    print("🔍 诊断UI节点执行时间显示功能...")
    print("=" * 50)
    
    # 1. 检查文件是否存在
    print("1. 检查文件是否存在:")
    files_to_check = [
        "custom_nodes/ui_duration_enhanced.py",
        "custom_nodes/simple_ui_duration.py", 
        "custom_nodes/enhanced_monitor.py",
        "custom_nodes/correct_patch.py"
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"   ✅ {file_path} 存在")
        else:
            print(f"   ❌ {file_path} 不存在")
    
    print()
    
    # 2. 检查main.py中的集成
    print("2. 检查main.py中的集成:")
    try:
        with open("main.py", "r", encoding="utf-8") as f:
            content = f.read()
            if "ui_duration_enhanced" in content:
                print("   ✅ main.py中包含ui_duration_enhanced导入")
            else:
                print("   ❌ main.py中缺少ui_duration_enhanced导入")
                
            if "UI节点执行时间显示已启用" in content:
                print("   ✅ main.py中包含UI执行时间显示启用代码")
            else:
                print("   ❌ main.py中缺少UI执行时间显示启用代码")
    except Exception as e:
        print(f"   ❌ 读取main.py失败: {e}")
    
    print()
    
    # 3. 检查模块导入
    print("3. 检查模块导入:")
    try:
        import custom_nodes.ui_duration_enhanced
        print("   ✅ custom_nodes.ui_duration_enhanced 导入成功")
    except Exception as e:
        print(f"   ❌ custom_nodes.ui_duration_enhanced 导入失败: {e}")
        traceback.print_exc()
    
    try:
        import custom_nodes.enhanced_monitor
        print("   ✅ custom_nodes.enhanced_monitor 导入成功")
    except Exception as e:
        print(f"   ❌ custom_nodes.enhanced_monitor 导入失败: {e}")
    
    try:
        import custom_nodes.correct_patch
        print("   ✅ custom_nodes.correct_patch 导入成功")
    except Exception as e:
        print(f"   ❌ custom_nodes.correct_patch 导入失败: {e}")
    
    print()
    
    # 4. 检查execution模块状态
    print("4. 检查execution模块状态:")
    try:
        import execution
        print(f"   ✅ execution模块导入成功")
        print(f"   📝 execution.execute函数名: {execution.execute.__name__}")
        
        # 检查是否被修补
        if hasattr(execution.execute, '__wrapped__'):
            print("   ✅ execution.execute已被修补")
        else:
            print("   ⚠️  execution.execute可能未被修补")
            
    except Exception as e:
        print(f"   ❌ execution模块导入失败: {e}")
    
    print()
    
    # 5. 检查ComfyUI启动日志
    print("5. 建议检查ComfyUI启动日志:")
    print("   启动ComfyUI时应该看到以下消息:")
    print("   🔍 增强版资源监控已启用")
    print("   ⏱️  增强版UI节点执行时间显示已启用")
    print("   如果没有看到这些消息，说明功能未启用")
    
    print()
    print("=" * 50)
    print("诊断完成！")

if __name__ == "__main__":
    diagnose_ui_duration()

