#!/usr/bin/env python3
"""
运行ComfyUI并手动应用监控
最简单的解决方案
"""

import sys
import os
import subprocess

def run_comfyui_with_monitoring():
    """运行ComfyUI并应用监控"""
    print("🚀 启动ComfyUI with 资源监控...")
    
    # 设置环境变量
    env = os.environ.copy()
    env['PYTHONPATH'] = os.getcwd() + ':' + env.get('PYTHONPATH', '')
    
    # 创建启动脚本
    startup_script = '''
import sys
import os

# 添加ComfyUI路径
sys.path.insert(0, os.getcwd())

# 应用监控补丁
try:
    from custom_nodes.execution_engine_monitor import get_monitor
    from custom_nodes.execution_patch import apply_patch
    
    if apply_patch():
        monitor = get_monitor()
        monitor.enable()
        print("🔍 资源监控已启用")
    else:
        print("⚠️  资源监控启用失败")
except Exception as e:
    print(f"⚠️  资源监控设置失败: {e}")

# 导入并启动ComfyUI
from main import start_comfyui
start_comfyui()
'''
    
    # 写入临时启动脚本
    with open('temp_startup.py', 'w', encoding='utf-8') as f:
        f.write(startup_script)
    
    try:
        # 运行ComfyUI
        print("🔍 应用监控补丁...")
        result = subprocess.run([sys.executable, 'temp_startup.py'], env=env)
        return result.returncode == 0
    except KeyboardInterrupt:
        print("\n⏹️  用户中断")
        return False
    except Exception as e:
        print(f"❌ 启动失败: {e}")
        return False
    finally:
        # 清理临时文件
        if os.path.exists('temp_startup.py'):
            os.remove('temp_startup.py')

def main():
    """主函数"""
    print("🎯 ComfyUI资源监控启动器")
    print("这个脚本会:")
    print("1. 自动应用监控补丁")
    print("2. 启动ComfyUI")
    print("3. 监控所有节点的资源使用")
    print()
    
    input("按回车键开始...")
    
    success = run_comfyui_with_monitoring()
    
    if success:
        print("✅ ComfyUI正常退出")
    else:
        print("❌ ComfyUI异常退出")

if __name__ == "__main__":
    main()
