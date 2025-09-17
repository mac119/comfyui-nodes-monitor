#!/usr/bin/env python3
"""
简单的ComfyUI监控集成
直接修改main.py来添加监控功能
"""

import os
import shutil

def integrate_monitoring():
    """集成监控到ComfyUI"""
    print("🔧 集成监控到ComfyUI...")
    
    # 备份原始main.py
    if not os.path.exists('main.py.backup'):
        shutil.copy('main.py', 'main.py.backup')
        print("✅ 已备份原始main.py")
    
    # 读取原始main.py
    with open('main.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 添加监控导入
    monitoring_import = '''
# 资源监控导入
try:
    from custom_nodes.execution_engine_monitor import get_monitor
    from custom_nodes.execution_patch import apply_patch
    MONITORING_AVAILABLE = True
except ImportError:
    MONITORING_AVAILABLE = False
'''
    
    # 在imports后添加监控代码
    if 'MONITORING_AVAILABLE' not in content:
        # 找到最后一个import语句
        lines = content.split('\n')
        last_import_line = 0
        for i, line in enumerate(lines):
            if line.strip().startswith('import ') or line.strip().startswith('from '):
                last_import_line = i
        
        # 在最后一个import后插入监控代码
        lines.insert(last_import_line + 1, monitoring_import)
        content = '\n'.join(lines)
    
    # 在start_comfyui函数开始处添加监控启动代码
    monitoring_startup = '''
    # 启动资源监控
    if MONITORING_AVAILABLE:
        try:
            if apply_patch():
                monitor = get_monitor()
                monitor.enable()
                print("🔍 资源监控已启用")
            else:
                print("⚠️  资源监控启用失败")
        except Exception as e:
            print(f"⚠️  资源监控设置失败: {e}")
'''
    
    # 在start_comfyui函数开始处添加监控代码
    if '启动资源监控' not in content:
        content = content.replace(
            'def start_comfyui():\n    import comfy.options',
            f'def start_comfyui():\n{monitoring_startup}\n    import comfy.options'
        )
    
    # 写回文件
    with open('main.py', 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ 监控集成完成")
    print("📋 现在可以运行: python main.py")

def restore_original():
    """恢复原始main.py"""
    if os.path.exists('main.py.backup'):
        shutil.copy('main.py.backup', 'main.py')
        print("✅ 已恢复原始main.py")
    else:
        print("❌ 找不到备份文件")

def main():
    """主函数"""
    print("🚀 ComfyUI监控集成工具")
    print("1. 集成监控")
    print("2. 恢复原始")
    
    choice = input("请选择操作 (1/2): ").strip()
    
    if choice == '1':
        integrate_monitoring()
    elif choice == '2':
        restore_original()
    else:
        print("❌ 无效选择")

if __name__ == "__main__":
    main()
