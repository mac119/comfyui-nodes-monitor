#!/usr/bin/env python3
import sys
import os
import importlib

sys.path.insert(0, '/data/ComfyUI')

def force_reload_custom_scripts():
    """强制重新加载 ComfyUI-Custom-Scripts"""
    try:
        scripts_path = '/data/ComfyUI/custom_nodes/ComfyUI-Custom-Scripts'
        
        # 清除可能的缓存模块
        modules_to_remove = []
        for module_name in sys.modules:
            if 'custom_scripts' in module_name.lower() or 'ComfyUI-Custom-Scripts' in module_name:
                modules_to_remove.append(module_name)
        
        for module_name in modules_to_remove:
            del sys.modules[module_name]
            print(f"清除缓存模块: {module_name}")
        
        # 重新导入
        if os.path.exists(os.path.join(scripts_path, '__init__.py')):
            sys.path.insert(0, scripts_path)
            import importlib.util
            
            spec = importlib.util.spec_from_file_location(
                "comfyui_custom_scripts", 
                os.path.join(scripts_path, '__init__.py')
            )
            
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                if hasattr(module, 'NODE_CLASS_MAPPINGS'):
                    print(f"✅ 成功重新加载，节点数量: {len(module.NODE_CLASS_MAPPINGS)}")
                    return module.NODE_CLASS_MAPPINGS
                else:
                    print("❌ 重新加载后仍未找到 NODE_CLASS_MAPPINGS")
            else:
                print("❌ 无法创建模块规范")
        else:
            print("❌ __init__.py 不存在")
            
    except Exception as e:
        print(f"❌ 强制重载失败: {e}")
        import traceback
        traceback.print_exc()
    
    return None

mappings = force_reload_custom_scripts()
if mappings:
    target_nodes = ['Text Concatenate', 'DisplayAny', 'StringFunction']
    for node in target_nodes:
        if node in mappings:
            print(f"✅ 确认节点可用: {node}")
        else:
            print(f"❌ 节点仍然缺失: {node}")
