#!/usr/bin/env python3
"""
修复ComfyUI监控系统
确保监控功能正常工作
"""

import sys
import os
import traceback

def fix_monitoring_issue():
    """修复监控问题"""
    print("🔧 修复ComfyUI监控系统...")
    
    try:
        # 1. 确保在正确的目录
        if not os.path.exists('main.py'):
            print("❌ 请在ComfyUI根目录运行此脚本")
            return False
        
        print("✅ 在ComfyUI根目录")
        
        # 2. 检查监控文件
        required_files = [
            'custom_nodes/enhanced_monitor.py',
            'custom_nodes/enhanced_patch.py'
        ]
        
        for file in required_files:
            if not os.path.exists(file):
                print(f"❌ 缺少文件: {file}")
                return False
            print(f"✅ {file} 存在")
        
        # 3. 测试监控模块
        print("\n🧪 测试监控模块...")
        
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        from custom_nodes.enhanced_patch import apply_patch
        
        # 获取监控器
        monitor = get_enhanced_monitor()
        print("✅ 监控器获取成功")
        
        # 启用监控
        monitor.enable()
        print("✅ 监控已启用")
        
        # 应用补丁
        if apply_patch():
            print("✅ 补丁应用成功")
        else:
            print("❌ 补丁应用失败")
            return False
        
        # 4. 测试监控功能
        print("\n🧪 测试监控功能...")
        
        # 模拟节点监控
        monitor.start_node_monitoring("test_node", "TestNode", "test_prompt", "TestNode")
        import time
        time.sleep(0.1)
        monitor.end_node_monitoring("test_node", success=True)
        
        print("✅ 监控功能测试成功")
        
        # 5. 检查日志文件
        print("\n📁 检查日志文件...")
        
        log_files = monitor.get_log_files()
        print(f"日志目录: {log_files['log_dir']}")
        print(f"日志文件: {log_files['log_file']}")
        print(f"CSV文件: {log_files['csv_file']}")
        
        # 检查文件是否存在
        if os.path.exists(log_files['log_file']):
            size = os.path.getsize(log_files['log_file'])
            print(f"✅ 日志文件存在，大小: {size} 字节")
        else:
            print("❌ 日志文件不存在")
        
        if os.path.exists(log_files['csv_file']):
            size = os.path.getsize(log_files['csv_file'])
            print(f"✅ CSV文件存在，大小: {size} 字节")
        else:
            print("❌ CSV文件不存在")
        
        # 6. 创建测试工作流
        print("\n🧪 创建测试工作流...")
        
        # 模拟多个节点
        test_nodes = [
            ("1", "LoadImage", "test_prompt_2", "LoadImage"),
            ("2", "KSampler", "test_prompt_2", "KSampler"),
            ("3", "VAEEncode", "test_prompt_2", "VAEEncode"),
        ]
        
        for node_id, node_type, prompt_id, node_name in test_nodes:
            monitor.start_node_monitoring(node_id, node_type, prompt_id, node_name)
            time.sleep(0.05)  # 模拟处理时间
            monitor.end_node_monitoring(node_id, success=True)
        
        print("✅ 测试工作流完成")
        
        # 7. 检查最终日志
        print("\n📊 检查最终日志...")
        
        if os.path.exists(log_files['log_file']):
            with open(log_files['log_file'], 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"日志文件内容长度: {len(content)} 字符")
                if content:
                    print("✅ 日志文件有内容")
                    print("前几行内容:")
                    lines = content.split('\n')[:5]
                    for line in lines:
                        if line.strip():
                            print(f"  {line}")
                else:
                    print("❌ 日志文件为空")
        
        if os.path.exists(log_files['csv_file']):
            with open(log_files['csv_file'], 'r', encoding='utf-8') as f:
                content = f.read()
                print(f"CSV文件内容长度: {len(content)} 字符")
                if content:
                    print("✅ CSV文件有内容")
                    lines = content.split('\n')[:3]
                    for line in lines:
                        if line.strip():
                            print(f"  {line}")
                else:
                    print("❌ CSV文件为空")
        
        print("\n🎉 监控系统修复完成！")
        return True
        
    except Exception as e:
        print(f"❌ 修复失败: {e}")
        traceback.print_exc()
        return False

def create_manual_patch():
    """创建手动补丁"""
    print("\n🔧 创建手动补丁...")
    
    try:
        # 读取main.py
        with open('main.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否已经有监控代码
        if 'enhanced_monitor' in content:
            print("✅ main.py已包含监控代码")
            return True
        
        # 添加监控代码
        monitoring_code = '''
    # 启动增强版资源监控
    try:
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        from custom_nodes.enhanced_patch import apply_patch
        
        if apply_patch():
            monitor = get_enhanced_monitor()
            monitor.enable()
            print("🔍 增强版资源监控已启用")
            print(f"📁 监控日志目录: {monitor.log_dir}")
        else:
            print("⚠️  增强版资源监控启用失败")
    except Exception as e:
        print(f"⚠️  增强版资源监控设置失败: {e}")
'''
        
        # 在start_comfyui函数开始处添加监控代码
        if 'def start_comfyui(asyncio_loop=None):' in content:
            content = content.replace(
                'def start_comfyui(asyncio_loop=None):\n    """',
                f'def start_comfyui(asyncio_loop=None):\n{monitoring_code}\n    """'
            )
            
            # 写回文件
            with open('main.py', 'w', encoding='utf-8') as f:
                f.write(content)
            
            print("✅ 手动补丁创建成功")
            return True
        else:
            print("❌ 找不到start_comfyui函数")
            return False
            
    except Exception as e:
        print(f"❌ 创建手动补丁失败: {e}")
        return False

def main():
    """主函数"""
    print("🚀 ComfyUI监控系统修复工具\n")
    
    # 修复监控系统
    if fix_monitoring_issue():
        print("\n✅ 监控系统修复成功")
        print("\n📋 下一步:")
        print("1. 运行: python main.py")
        print("2. 在ComfyUI中执行工作流")
        print("3. 检查 monitoring_logs/ 目录中的日志文件")
    else:
        print("\n❌ 监控系统修复失败")
        print("\n🔧 尝试创建手动补丁...")
        
        if create_manual_patch():
            print("✅ 手动补丁创建成功")
            print("\n📋 下一步:")
            print("1. 运行: python main.py")
            print("2. 在ComfyUI中执行工作流")
            print("3. 检查 monitoring_logs/ 目录中的日志文件")
        else:
            print("❌ 手动补丁创建失败")

if __name__ == "__main__":
    main()
