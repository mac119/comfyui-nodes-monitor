"""
ComfyUI Prompt ID 辅助工具
帮助获取和管理 prompt_id
"""

import uuid
import time
import logging
from typing import Dict, Any, Optional
from comfy.comfy_types import ComfyNodeABC, InputTypeDict, IO
from comfy_execution.utils import get_executing_context

class PromptIDHelper:
    """Prompt ID 辅助类"""
    
    def __init__(self):
        self.active_prompts = {}
        self.prompt_counter = 0
    
    def generate_prompt_id(self, prefix: str = "workflow") -> str:
        """生成新的 prompt_id"""
        self.prompt_counter += 1
        timestamp = int(time.time())
        return f"{prefix}_{timestamp}_{self.prompt_counter}"
    
    def get_current_prompt_id(self) -> Optional[str]:
        """获取当前执行的 prompt_id"""
        context = get_executing_context()
        if context:
            return context.prompt_id
        return None
    
    def register_prompt(self, prompt_id: str, workflow_data: Dict[str, Any]):
        """注册工作流"""
        self.active_prompts[prompt_id] = {
            'workflow': workflow_data,
            'start_time': time.time(),
            'status': 'running',
            'nodes': {}
        }
        logging.info(f"注册工作流: {prompt_id}")
    
    def get_prompt_info(self, prompt_id: str) -> Optional[Dict[str, Any]]:
        """获取工作流信息"""
        return self.active_prompts.get(prompt_id)
    
    def list_active_prompts(self) -> Dict[str, Any]:
        """列出所有活跃的工作流"""
        return {
            prompt_id: {
                'start_time': info['start_time'],
                'status': info['status'],
                'duration': time.time() - info['start_time'],
                'node_count': len(info['nodes'])
            }
            for prompt_id, info in self.active_prompts.items()
        }

# 全局辅助器实例
prompt_helper = PromptIDHelper()

class GetPromptIDNode(ComfyNodeABC):
    """获取当前 prompt_id 的节点"""
    
    @classmethod
    def INPUT_TYPES(cls) -> InputTypeDict:
        return {
            "required": {},
            "optional": {
                "custom_id": (IO.STRING, {"default": ""}),
            }
        }
    
    RETURN_TYPES = (IO.STRING, IO.STRING, IO.STRING)
    RETURN_NAMES = ("prompt_id", "node_id", "timestamp")
    FUNCTION = "get_ids"
    CATEGORY = "utils"
    DESCRIPTION = "获取当前执行的 prompt_id 和 node_id"
    
    def get_ids(self, custom_id: str = ""):
        """获取ID信息"""
        # 获取当前执行上下文
        context = get_executing_context()
        
        if context:
            prompt_id = context.prompt_id
            node_id = context.node_id
        else:
            prompt_id = "no_context"
            node_id = "no_context"
        
        # 生成时间戳
        timestamp = str(int(time.time()))
        
        # 如果提供了自定义ID，使用它
        if custom_id:
            prompt_id = custom_id
        
        return (prompt_id, node_id, timestamp)

class GeneratePromptIDNode(ComfyNodeABC):
    """生成新的 prompt_id 的节点"""
    
    @classmethod
    def INPUT_TYPES(cls) -> InputTypeDict:
        return {
            "required": {
                "prefix": (IO.STRING, {"default": "workflow"}),
            }
        }
    
    RETURN_TYPES = (IO.STRING,)
    RETURN_NAMES = ("prompt_id",)
    FUNCTION = "generate_id"
    CATEGORY = "utils"
    DESCRIPTION = "生成新的 prompt_id"
    
    def generate_id(self, prefix: str):
        """生成新的 prompt_id"""
        prompt_id = prompt_helper.generate_prompt_id(prefix)
        return (prompt_id,)

class ListPromptsNode(ComfyNodeABC):
    """列出所有活跃工作流的节点"""
    
    @classmethod
    def INPUT_TYPES(cls) -> InputTypeDict:
        return {
            "required": {},
        }
    
    RETURN_TYPES = (IO.STRING,)
    RETURN_NAMES = ("prompt_list",)
    FUNCTION = "list_prompts"
    CATEGORY = "utils"
    DESCRIPTION = "列出所有活跃的工作流"
    
    def list_prompts(self):
        """列出活跃的工作流"""
        prompts = prompt_helper.list_active_prompts()
        
        if not prompts:
            return ("没有活跃的工作流",)
        
        lines = ["=== 活跃的工作流 ==="]
        for prompt_id, info in prompts.items():
            lines.append(f"ID: {prompt_id}")
            lines.append(f"  状态: {info['status']}")
            lines.append(f"  运行时间: {info['duration']:.2f} 秒")
            lines.append(f"  节点数: {info['node_count']}")
            lines.append("")
        
        return ("\n".join(lines),)

class PromptIDMonitorNode(ComfyNodeABC):
    """Prompt ID 监控节点"""
    
    @classmethod
    def INPUT_TYPES(cls) -> InputTypeDict:
        return {
            "required": {
                "action": (["start", "stop", "status"], {"default": "status"}),
                "prompt_id": (IO.STRING, {"default": ""}),
            }
        }
    
    RETURN_TYPES = (IO.STRING,)
    RETURN_NAMES = ("status",)
    FUNCTION = "monitor"
    CATEGORY = "monitoring"
    DESCRIPTION = "监控 prompt_id 的状态"
    
    def monitor(self, action: str, prompt_id: str):
        """监控操作"""
        if action == "start":
            if not prompt_id:
                prompt_id = prompt_helper.generate_prompt_id()
            
            # 注册工作流（这里需要工作流数据，实际使用时需要传入）
            prompt_helper.register_prompt(prompt_id, {})
            return (f"开始监控工作流: {prompt_id}",)
        
        elif action == "stop":
            if prompt_id in prompt_helper.active_prompts:
                prompt_helper.active_prompts[prompt_id]['status'] = 'stopped'
                return (f"停止监控工作流: {prompt_id}",)
            else:
                return (f"工作流不存在: {prompt_id}",)
        
        elif action == "status":
            if not prompt_id:
                # 获取当前执行的 prompt_id
                current_id = prompt_helper.get_current_prompt_id()
                if current_id:
                    prompt_id = current_id
                else:
                    return ("没有当前执行的工作流",)
            
            info = prompt_helper.get_prompt_info(prompt_id)
            if info:
                duration = time.time() - info['start_time']
                return (f"工作流 {prompt_id} 状态: {info['status']}, 运行时间: {duration:.2f} 秒",)
            else:
                return (f"工作流不存在: {prompt_id}",)
        
        return ("无效操作",)

# 注册节点
NODE_CLASS_MAPPINGS = {
    "GetPromptID": GetPromptIDNode,
    "GeneratePromptID": GeneratePromptIDNode,
    "ListPrompts": ListPromptsNode,
    "PromptIDMonitor": PromptIDMonitorNode,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "GetPromptID": "Get Prompt ID",
    "GeneratePromptID": "Generate Prompt ID", 
    "ListPrompts": "List Prompts",
    "PromptIDMonitor": "Prompt ID Monitor",
}

def get_current_prompt_id() -> Optional[str]:
    """获取当前 prompt_id 的便捷函数"""
    return prompt_helper.get_current_prompt_id()

def generate_prompt_id(prefix: str = "workflow") -> str:
    """生成新的 prompt_id 的便捷函数"""
    return prompt_helper.generate_prompt_id(prefix)
