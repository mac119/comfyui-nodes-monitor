#!/usr/bin/env python3
"""
ComfyUI 启动脚本 - 带资源监控
自动应用执行引擎补丁，实现全局节点监控
"""

import sys
import os

# 确保在ComfyUI根目录
if not os.path.exists('main.py'):
    print("❌ 请在ComfyUI根目录运行此脚本")
    sys.exit(1)

def setup_monitoring():
    """设置监控"""
    try:
        # 导入监控模块
        from custom_nodes.execution_engine_monitor import get_monitor
        from custom_nodes.execution_patch import apply_patch
        
        # 应用补丁
        if apply_patch():
            monitor = get_monitor()
            monitor.enable()
            print("🔍 资源监控已启用")
            return True
        else:
            print("❌ 资源监控启用失败")
            return False
            
    except Exception as e:
        print(f"❌ 设置监控失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 启动ComfyUI with 资源监控...")
    
    # 设置监控
    if not setup_monitoring():
        print("⚠️  监控设置失败，继续启动ComfyUI...")
    
    # 导入并启动ComfyUI
    try:
        # 直接执行main.py
        import main
        main.start_comfyui()
    except Exception as e:
        print(f"❌ 启动ComfyUI失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
