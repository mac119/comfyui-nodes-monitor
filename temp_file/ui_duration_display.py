"""
ComfyUI Web UI 节点执行时间显示
在Web UI界面上显示每个节点的执行时间
"""

import time
import json
import functools
from typing import Dict, Any, Optional
from execution import execute as original_execute
from comfy_execution.utils import get_executing_context

# 全局变量存储节点执行时间
_node_execution_times: Dict[str, Dict[str, Any]] = {}

def patch_execution_with_ui_display():
    """修补执行引擎以在UI上显示节点执行时间"""
    
    @functools.wraps(original_execute)
    async def patched_execute(server, dynprompt, caches, current_item, extra_data, executed, prompt_id, execution_list, pending_subgraph_results, pending_async_nodes):
        """修补后的execute函数，添加UI时间显示"""
        unique_id = current_item
        display_node_id = dynprompt.get_display_node_id(unique_id)
        class_type = dynprompt.get_node(unique_id)['class_type']
        node_name = dynprompt.get_node(unique_id).get('_meta', {}).get('title', class_type)
        
        # 记录开始时间
        start_time = time.time()
        
        # 发送开始执行消息到UI
        if server.client_id is not None:
            server.send_sync("node_executing", {
                "node": unique_id,
                "display_node": display_node_id,
                "node_type": class_type,
                "node_name": node_name,
                "start_time": start_time,
                "prompt_id": prompt_id
            }, server.client_id)
        
        try:
            # 执行原始函数
            result = await original_execute(server, dynprompt, caches, current_item, extra_data, executed, prompt_id, execution_list, pending_subgraph_results, pending_async_nodes)
            
            # 计算执行时间
            end_time = time.time()
            duration = end_time - start_time
            
            # 发送执行完成消息到UI（包含执行时间）
            if server.client_id is not None:
                server.send_sync("node_executed", {
                    "node": unique_id,
                    "display_node": display_node_id,
                    "node_type": class_type,
                    "node_name": node_name,
                    "start_time": start_time,
                    "end_time": end_time,
                    "duration": duration,
                    "output": result[2] if len(result) > 2 else None,
                    "prompt_id": prompt_id
                }, server.client_id)
            
            return result
            
        except Exception as e:
            # 计算执行时间（即使失败）
            end_time = time.time()
            duration = end_time - start_time
            
            # 发送执行失败消息到UI（包含执行时间）
            if server.client_id is not None:
                server.send_sync("node_executed", {
                    "node": unique_id,
                    "display_node": display_node_id,
                    "node_type": class_type,
                    "node_name": node_name,
                    "start_time": start_time,
                    "end_time": end_time,
                    "duration": duration,
                    "error": str(e),
                    "prompt_id": prompt_id
                }, server.client_id)
            
            raise e
    
    # 替换原始函数
    import execution
    execution.execute = patched_execute
    
    print("✅ Web UI节点执行时间显示已启用")

def get_node_execution_times(prompt_id: str) -> Dict[str, Any]:
    """获取指定prompt的节点执行时间"""
    return _node_execution_times.get(prompt_id, {})

def clear_node_execution_times(prompt_id: str):
    """清除指定prompt的节点执行时间"""
    if prompt_id in _node_execution_times:
        del _node_execution_times[prompt_id]

# 自动应用补丁
patch_execution_with_ui_display()

