"""
ComfyUI 正确的执行引擎补丁
修补实际的节点执行函数
"""

import functools
import time
from execution import execute as original_execute
from custom_nodes.enhanced_monitor import get_enhanced_monitor

# 保存原始函数
_patched = False

def patch_execution_engine():
    """修补执行引擎以添加增强监控功能"""
    global _patched
    
    if _patched:
        return True
    
    try:
        # 获取增强版监控器
        monitor = get_enhanced_monitor()
        
        # 修补 execute 函数
        @functools.wraps(original_execute)
        async def patched_execute(server, dynprompt, caches, current_item, extra_data, executed, prompt_id, execution_list, pending_subgraph_results, pending_async_nodes):
            """修补后的execute函数"""
            # 获取节点信息
            unique_id = current_item
            real_node_id = dynprompt.get_real_node_id(unique_id)
            display_node_id = dynprompt.get_display_node_id(unique_id)
            class_type = dynprompt.get_node(unique_id)['class_type']
            node_name = dynprompt.get_node(unique_id).get('_meta', {}).get('title', class_type)
            
            # 开始监控
            monitor.start_node_monitoring(unique_id, class_type, prompt_id, node_name)
            
            try:
                # 执行原始函数
                result = await original_execute(server, dynprompt, caches, current_item, extra_data, executed, prompt_id, execution_list, pending_subgraph_results, pending_async_nodes)
                
                # 结束监控（成功）
                monitor.end_node_monitoring(unique_id, success=True)
                
                return result
                
            except Exception as e:
                # 结束监控（失败）
                monitor.end_node_monitoring(unique_id, success=False, error_message=str(e))
                raise
        
        # 替换原始函数
        import execution
        execution.execute = patched_execute
        
        _patched = True
        return True
        
    except Exception as e:
        print(f"❌ 修补执行引擎失败: {e}")
        return False

def unpatch_execution_engine():
    """恢复原始执行引擎"""
    global _patched
    
    if not _patched:
        return True
    
    try:
        import execution
        execution.execute = original_execute
        _patched = False
        return True
    except Exception as e:
        print(f"❌ 恢复执行引擎失败: {e}")
        return False

def apply_patch():
    """应用正确的补丁"""
    try:
        if patch_execution_engine():
            print("✅ 正确的执行引擎补丁应用成功")
            return True
        else:
            print("❌ 正确的执行引擎补丁应用失败")
            return False
    except Exception as e:
        print(f"❌ 正确的执行引擎补丁应用异常: {e}")
        return False

def remove_patch():
    """移除补丁"""
    try:
        if unpatch_execution_engine():
            print("✅ 正确的执行引擎补丁移除成功")
            return True
        else:
            print("❌ 正确的执行引擎补丁移除失败")
            return False
    except Exception as e:
        print(f"❌ 正确的执行引擎补丁移除异常: {e}")
        return False

