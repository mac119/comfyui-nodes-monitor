"""
ComfyUI 增强版执行引擎补丁
支持详细日志记录的补丁系统
"""

import functools
import time
from execution import PromptExecutor
from custom_nodes.enhanced_monitor import get_enhanced_monitor

# 保存原始方法
_original_execute_node = None
_original_execute_prompt = None

def patch_execution_engine():
    """修补执行引擎以添加增强监控功能"""
    global _original_execute_node, _original_execute_prompt
    
    # 获取增强版监控器
    monitor = get_enhanced_monitor()
    
    # 修补 PromptExecutor.execute_node 方法
    if hasattr(PromptExecutor, 'execute_node') and _original_execute_node is None:
        _original_execute_node = PromptExecutor.execute_node
        
        @functools.wraps(_original_execute_node)
        def patched_execute_node(self, node_id, prompt, extra_data, execute_outputs, executed, prompt_id, outputs, current_item, execution_context):
            """修补后的execute_node方法"""
            # 获取节点信息
            node_type = prompt[node_id]['class_type'] if node_id in prompt else 'unknown'
            node_name = prompt[node_id].get('_meta', {}).get('title', node_type) if node_id in prompt else node_type
            
            # 开始监控
            monitor.start_node_monitoring(node_id, node_type, prompt_id, node_name)
            
            try:
                # 执行原始方法
                result = _original_execute_node(self, node_id, prompt, extra_data, execute_outputs, executed, prompt_id, outputs, current_item, execution_context)
                
                # 结束监控（成功）
                monitor.end_node_monitoring(node_id, success=True)
                
                return result
                
            except Exception as e:
                # 结束监控（失败）
                monitor.end_node_monitoring(node_id, success=False, error_message=str(e))
                raise
    
    # 修补 PromptExecutor.execute_prompt 方法
    if hasattr(PromptExecutor, 'execute_prompt') and _original_execute_prompt is None:
        _original_execute_prompt = PromptExecutor.execute_prompt
        
        @functools.wraps(_original_execute_prompt)
        def patched_execute_prompt(self, prompt, prompt_id, extra_data, execute_outputs, current_item, execution_context):
            """修补后的execute_prompt方法"""
            # 开始工作流监控
            monitor.start_node_monitoring(f"workflow_{prompt_id}", "Workflow", prompt_id, "Complete Workflow")
            
            try:
                # 执行原始方法
                result = _original_execute_prompt(self, prompt, prompt_id, extra_data, execute_outputs, current_item, execution_context)
                
                # 结束工作流监控
                monitor.end_node_monitoring(f"workflow_{prompt_id}", success=True)
                
                return result
                
            except Exception as e:
                # 结束工作流监控（失败）
                monitor.end_node_monitoring(f"workflow_{prompt_id}", success=False, error_message=str(e))
                raise
    
    # 应用补丁
    if _original_execute_node:
        PromptExecutor.execute_node = patched_execute_node
    if _original_execute_prompt:
        PromptExecutor.execute_prompt = patched_execute_prompt

def unpatch_execution_engine():
    """恢复原始执行引擎"""
    global _original_execute_node, _original_execute_prompt
    
    if _original_execute_node:
        PromptExecutor.execute_node = _original_execute_node
        _original_execute_node = None
    
    if _original_execute_prompt:
        PromptExecutor.execute_prompt = _original_execute_prompt
        _original_execute_prompt = None

def apply_patch():
    """应用增强版补丁"""
    try:
        patch_execution_engine()
        print("✅ 增强版执行引擎补丁应用成功")
        return True
    except Exception as e:
        print(f"❌ 增强版执行引擎补丁应用失败: {e}")
        return False

def remove_patch():
    """移除补丁"""
    try:
        unpatch_execution_engine()
        print("✅ 增强版执行引擎补丁移除成功")
        return True
    except Exception as e:
        print(f"❌ 增强版执行引擎补丁移除失败: {e}")
        return False

