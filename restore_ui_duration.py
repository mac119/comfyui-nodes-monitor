#!/usr/bin/env python3
"""
恢复UI节点执行时间显示功能
"""

import os
import sys

def restore_ui_duration():
    """恢复UI执行时间显示功能"""
    print("🔧 恢复UI节点执行时间显示功能...")
    
    # 1. 检查并创建custom_nodes目录
    if not os.path.exists("custom_nodes"):
        os.makedirs("custom_nodes")
        print("✅ 创建custom_nodes目录")
    
    # 2. 检查ui_duration_enhanced.py是否存在
    if not os.path.exists("custom_nodes/ui_duration_enhanced.py"):
        print("❌ custom_nodes/ui_duration_enhanced.py 不存在")
        return False
    
    # 3. 检查main.py中的集成
    try:
        with open("main.py", "r", encoding="utf-8") as f:
            content = f.read()
            if "ui_duration_enhanced" not in content:
                print("❌ main.py中缺少ui_duration_enhanced导入")
                return False
            else:
                print("✅ main.py中包含ui_duration_enhanced导入")
    except Exception as e:
        print(f"❌ 读取main.py失败: {e}")
        return False
    
    # 4. 测试模块导入
    try:
        import custom_nodes.ui_duration_enhanced
        print("✅ custom_nodes.ui_duration_enhanced 导入成功")
    except Exception as e:
        print(f"❌ custom_nodes.ui_duration_enhanced 导入失败: {e}")
        return False
    
    # 5. 检查execution模块
    try:
        import execution
        print(f"✅ execution模块导入成功")
        print(f"📝 execution.execute函数名: {execution.execute.__name__}")
    except Exception as e:
        print(f"❌ execution模块导入失败: {e}")
        return False
    
    print("\n🎯 恢复步骤:")
    print("1. 重启ComfyUI")
    print("2. 查看启动日志，应该看到: '⏱️ 增强版UI节点执行时间显示已启用'")
    print("3. 在Web UI中执行工作流")
    print("4. 节点执行完成后应该显示执行时间")
    
    return True

if __name__ == "__main__":
    restore_ui_duration()
