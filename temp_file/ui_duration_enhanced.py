"""
ComfyUI 增强版UI执行时间显示
在Web UI界面上显示每个节点的执行时间，包括节点标题显示
"""

import time
import functools
from execution import execute as original_execute

# 存储节点开始时间
_node_start_times: dict = {}

def patch_execution_with_enhanced_ui():
    """修补执行引擎，增强UI显示节点执行时间"""
    
    @functools.wraps(original_execute)
    async def patched_execute(server, dynprompt, caches, current_item, extra_data, executed, prompt_id, execution_list, pending_subgraph_results, pending_async_nodes):
        """修补后的execute函数"""
        unique_id = current_item
        display_node_id = dynprompt.get_display_node_id(unique_id)
        class_type = dynprompt.get_node(unique_id)['class_type']
        node_name = dynprompt.get_node(unique_id).get('_meta', {}).get('title', class_type)
        
        # 记录开始时间
        start_time = time.time()
        _node_start_times[unique_id] = {
            'start_time': start_time,
            'class_type': class_type,
            'node_name': node_name
        }
        
        # 发送节点开始执行消息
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
            
            # 发送增强的executed消息（包含执行时间）
            if server.client_id is not None:
                server.send_sync("executed", {
                    "node": unique_id,
                    "display_node": display_node_id,
                    "output": result[2] if len(result) > 2 else None,
                    "prompt_id": prompt_id,
                    "execution_time": duration,  # 执行时间（秒）
                    "execution_time_ms": int(duration * 1000),  # 执行时间（毫秒）
                    "start_time": start_time,
                    "end_time": end_time,
                    "node_type": class_type,
                    "node_name": node_name
                }, server.client_id)
            
            # 清理开始时间记录
            if unique_id in _node_start_times:
                del _node_start_times[unique_id]
            
            return result
            
        except Exception as e:
            # 即使失败也计算执行时间
            end_time = time.time()
            duration = end_time - start_time
            
            # 发送增强的executed消息（包含执行时间和错误）
            if server.client_id is not None:
                server.send_sync("executed", {
                    "node": unique_id,
                    "display_node": display_node_id,
                    "output": None,
                    "prompt_id": prompt_id,
                    "execution_time": duration,
                    "execution_time_ms": int(duration * 1000),
                    "start_time": start_time,
                    "end_time": end_time,
                    "node_type": class_type,
                    "node_name": node_name,
                    "error": str(e)
                }, server.client_id)
            
            # 清理开始时间记录
            if unique_id in _node_start_times:
                del _node_start_times[unique_id]
            
            raise e
    
    # 替换原始函数
    import execution
    execution.execute = patched_execute
    
    print("✅ 增强版UI节点执行时间显示已启用")
    print("📊 节点执行时间将显示在Web UI界面上")

def get_node_execution_times(prompt_id: str) -> dict:
    """获取指定prompt的节点执行时间"""
    return _node_start_times

def clear_node_execution_times(prompt_id: str):
    """清除指定prompt的节点执行时间"""
    _node_start_times.clear()

# 自动应用补丁
patch_execution_with_enhanced_ui()
