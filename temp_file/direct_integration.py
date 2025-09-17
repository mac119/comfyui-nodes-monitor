"""
ComfyUI 直接集成监控
通过直接修改ComfyUI代码来集成监控功能
"""

import os
import shutil
from pathlib import Path

def integrate_monitoring_directly():
    """直接集成监控到ComfyUI"""
    print("🔧 直接集成监控到ComfyUI...")
    
    try:
        # 1. 备份原始文件
        if not os.path.exists('main.py.backup'):
            shutil.copy('main.py', 'main.py.backup')
            print("✅ 已备份原始main.py")
        
        # 2. 读取main.py
        with open('main.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 3. 检查是否已经集成
        if 'direct_monitoring' in content:
            print("✅ 监控已集成")
            return True
        
        # 4. 添加监控代码
        monitoring_code = '''
# 直接集成监控
try:
    from custom_nodes.enhanced_monitor import get_enhanced_monitor
    from custom_nodes.correct_patch import apply_patch
    
    # 应用补丁
    if apply_patch():
        monitor = get_enhanced_monitor()
        monitor.enable()
        print("🔍 直接集成监控已启用")
        print(f"📁 监控日志目录: {monitor.log_dir}")
        
        # 全局监控器
        global_monitor = monitor
    else:
        print("⚠️  直接集成监控启用失败")
        global_monitor = None
except Exception as e:
    print(f"⚠️  直接集成监控设置失败: {e}")
    global_monitor = None
'''
        
        # 5. 在imports后添加监控代码
        import_end = content.find('if __name__ == "__main__":')
        if import_end == -1:
            print("❌ 找不到main函数")
            return False
        
        # 在imports后插入监控代码
        new_content = content[:import_end] + monitoring_code + '\n' + content[import_end:]
        
        # 6. 写回文件
        with open('main.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("✅ 直接集成监控完成")
        return True
        
    except Exception as e:
        print(f"❌ 直接集成监控失败: {e}")
        return False

def create_test_workflow():
    """创建测试工作流"""
    print("\n🧪 创建测试工作流...")
    
    try:
        # 创建测试工作流文件
        test_workflow = {
            "1": {
                "inputs": {
                    "text": "test image"
                },
                "class_type": "LoadImage",
                "_meta": {
                    "title": "LoadImage"
                }
            },
            "2": {
                "inputs": {
                    "text": "test prompt"
                },
                "class_type": "KSampler",
                "_meta": {
                    "title": "KSampler"
                }
            },
            "3": {
                "inputs": {
                    "text": "test output"
                },
                "class_type": "SaveImage",
                "_meta": {
                    "title": "SaveImage"
                }
            }
        }
        
        with open('test_workflow.json', 'w', encoding='utf-8') as f:
            import json
            json.dump(test_workflow, f, indent=2)
        
        print("✅ 测试工作流创建成功: test_workflow.json")
        return True
        
    except Exception as e:
        print(f"❌ 测试工作流创建失败: {e}")
        return False

def test_direct_monitoring():
    """测试直接监控"""
    print("\n🧪 测试直接监控...")
    
    try:
        import sys
        import os
        sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        
        from custom_nodes.enhanced_monitor import get_enhanced_monitor
        from custom_nodes.correct_patch import apply_patch
        
        # 应用补丁
        if apply_patch():
            monitor = get_enhanced_monitor()
            monitor.enable()
            print("✅ 监控器启用成功")
            
            # 模拟工作流执行
            prompt_id = "test_prompt_direct"
            
            # 模拟多个节点
            test_nodes = [
                ("1", "LoadImage", prompt_id, "LoadImage"),
                ("2", "KSampler", prompt_id, "KSampler"),
                ("3", "VAEEncode", prompt_id, "VAEEncode"),
                ("4", "SaveImage", prompt_id, "SaveImage"),
            ]
            
            for node_id, node_type, pid, node_name in test_nodes:
                print(f"  执行节点: {node_name} ({node_type})")
                monitor.start_node_monitoring(node_id, node_type, pid, node_name)
                import time
                time.sleep(0.1)  # 模拟处理时间
                monitor.end_node_monitoring(node_id, success=True)
            
            print("✅ 直接监控测试成功")
            
            # 检查日志文件
            log_files = monitor.get_log_files()
            print(f"\n📁 日志文件信息:")
            print(f"  日志目录: {log_files['log_dir']}")
            print(f"  日志文件: {log_files['log_file']}")
            print(f"  CSV文件: {log_files['csv_file']}")
            
            # 检查文件内容
            if os.path.exists(log_files['log_file']):
                size = os.path.getsize(log_files['log_file'])
                print(f"  日志文件大小: {size} 字节")
                if size > 0:
                    print("✅ 日志文件有内容")
                    with open(log_files['log_file'], 'r', encoding='utf-8') as f:
                        content = f.read()
                        lines = content.split('\n')
                        print(f"  日志行数: {len([l for l in lines if l.strip()])}")
                        print("  前几行内容:")
                        for i, line in enumerate(lines[:5]):
                            if line.strip():
                                print(f"    {line}")
                else:
                    print("❌ 日志文件为空")
            
            if os.path.exists(log_files['csv_file']):
                size = os.path.getsize(log_files['csv_file'])
                print(f"  CSV文件大小: {size} 字节")
                if size > 0:
                    print("✅ CSV文件有内容")
                    with open(log_files['csv_file'], 'r', encoding='utf-8') as f:
                        lines = f.readlines()
                        print(f"  CSV行数: {len(lines)}")
                        print("  前几行内容:")
                        for i, line in enumerate(lines[:3]):
                            print(f"    {i+1}: {line.strip()}")
                else:
                    print("❌ CSV文件为空")
            
            return True
            
    except Exception as e:
        print(f"❌ 直接监控测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    print("🚀 ComfyUI直接集成监控工具\n")
    
    # 集成监控
    if integrate_monitoring_directly():
        print("✅ 监控集成成功")
    else:
        print("❌ 监控集成失败")
        return
    
    # 创建测试工作流
    create_test_workflow()
    
    # 测试直接监控
    if test_direct_monitoring():
        print("\n🎉 直接监控测试成功！")
        print("\n📋 下一步:")
        print("1. 运行: python main.py")
        print("2. 在ComfyUI中执行工作流")
        print("3. 检查 monitoring_logs/ 目录中的日志文件")
    else:
        print("\n❌ 直接监控测试失败")

if __name__ == "__main__":
    main()

