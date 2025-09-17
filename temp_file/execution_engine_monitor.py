"""
ComfyUI 执行引擎集成监控
无需修改现有节点源代码，通过修改执行引擎实现全局监控
"""

import time
import psutil
import torch
import json
import logging
from typing import Dict, Any, Optional
from dataclasses import dataclass
from comfy_execution.utils import get_executing_context

@dataclass
class NodeResourceData:
    """节点资源数据"""
    node_id: str
    node_type: str
    prompt_id: str
    start_time: float
    end_time: float
    duration: float
    start_memory: int
    end_memory: int
    memory_delta: int
    start_gpu_memory: int
    end_gpu_memory: int
    gpu_memory_delta: int
    start_cpu_percent: float
    end_cpu_percent: float
    peak_cpu_percent: float
    success: bool
    error_message: Optional[str] = None

class ExecutionEngineMonitor:
    """执行引擎监控器"""
    
    def __init__(self):
        self.monitoring_data: Dict[str, Dict[str, NodeResourceData]] = {}
        self.current_node_data: Dict[str, Any] = {}
        self.enabled = True
        
    def start_node_monitoring(self, node_id: str, node_type: str, prompt_id: str):
        """开始监控节点"""
        if not self.enabled:
            return
            
        context = get_executing_context()
        if not context:
            return
            
        # 记录开始状态
        self.current_node_data[node_id] = {
            'node_type': node_type,
            'prompt_id': prompt_id,
            'start_time': time.time(),
            'start_memory': self._get_memory_usage(),
            'start_gpu_memory': self._get_gpu_memory_usage(),
            'start_cpu_percent': psutil.cpu_percent(),
            'peak_cpu_percent': 0
        }
        
        logging.info(f"🔍 开始监控节点: {node_type} (ID: {node_id})")
    
    def end_node_monitoring(self, node_id: str, success: bool = True, error_message: str = None):
        """结束监控节点"""
        if not self.enabled or node_id not in self.current_node_data:
            return
            
        data = self.current_node_data[node_id]
        
        # 记录结束状态
        end_time = time.time()
        end_memory = self._get_memory_usage()
        end_gpu_memory = self._get_gpu_memory_usage()
        end_cpu_percent = psutil.cpu_percent()
        
        # 计算资源消耗
        duration = end_time - data['start_time']
        memory_delta = end_memory - data['start_memory']
        gpu_memory_delta = end_gpu_memory - data['start_gpu_memory']
        
        # 创建资源数据对象
        resource_data = NodeResourceData(
            node_id=node_id,
            node_type=data['node_type'],
            prompt_id=data['prompt_id'],
            start_time=data['start_time'],
            end_time=end_time,
            duration=duration,
            start_memory=data['start_memory'],
            end_memory=end_memory,
            memory_delta=memory_delta,
            start_gpu_memory=data['start_gpu_memory'],
            end_gpu_memory=end_gpu_memory,
            gpu_memory_delta=gpu_memory_delta,
            start_cpu_percent=data['start_cpu_percent'],
            end_cpu_percent=end_cpu_percent,
            peak_cpu_percent=data['peak_cpu_percent'],
            success=success,
            error_message=error_message
        )
        
        # 存储数据
        if data['prompt_id'] not in self.monitoring_data:
            self.monitoring_data[data['prompt_id']] = {}
        
        self.monitoring_data[data['prompt_id']][node_id] = resource_data
        
        # 记录到日志
        self._log_node_resources(resource_data)
        
        # 清理当前数据
        del self.current_node_data[node_id]
    
    def update_peak_cpu(self, node_id: str):
        """更新峰值CPU使用率"""
        if node_id in self.current_node_data:
            current_cpu = psutil.cpu_percent()
            if current_cpu > self.current_node_data[node_id]['peak_cpu_percent']:
                self.current_node_data[node_id]['peak_cpu_percent'] = current_cpu
    
    def _get_memory_usage(self) -> int:
        """获取当前内存使用量（字节）"""
        process = psutil.Process()
        return process.memory_info().rss
    
    def _get_gpu_memory_usage(self) -> int:
        """获取当前GPU内存使用量（字节）"""
        try:
            if torch.cuda.is_available():
                return torch.cuda.memory_allocated()
            elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
                return torch.mps.current_allocated_memory()
            else:
                return 0
        except:
            return 0
    
    def _log_node_resources(self, data: NodeResourceData):
        """记录节点资源使用到日志"""
        status = "✅" if data.success else "❌"
        
        logging.info(f"{status} 节点资源消耗 - {data.node_type} (ID: {data.node_id}):")
        logging.info(f"  执行时间: {data.duration:.2f} 秒")
        logging.info(f"  内存变化: {data.memory_delta / (1024**2):.2f} MB")
        logging.info(f"  GPU内存变化: {data.gpu_memory_delta / (1024**2):.2f} MB")
        logging.info(f"  CPU使用率: {data.end_cpu_percent:.1f}%")
        logging.info(f"  峰值CPU: {data.peak_cpu_percent:.1f}%")
        
        if not data.success and data.error_message:
            logging.error(f"  错误信息: {data.error_message}")
    
    def get_prompt_summary(self, prompt_id: str) -> Dict[str, Any]:
        """获取工作流摘要"""
        if prompt_id not in self.monitoring_data:
            return {}
        
        nodes_data = self.monitoring_data[prompt_id]
        
        total_duration = sum(data.duration for data in nodes_data.values())
        total_memory_delta = sum(data.memory_delta for data in nodes_data.values())
        total_gpu_delta = sum(data.gpu_memory_delta for data in nodes_data.values())
        success_count = sum(1 for data in nodes_data.values() if data.success)
        error_count = len(nodes_data) - success_count
        
        return {
            'prompt_id': prompt_id,
            'total_nodes': len(nodes_data),
            'successful_nodes': success_count,
            'failed_nodes': error_count,
            'total_duration': total_duration,
            'total_memory_delta': total_memory_delta,
            'total_gpu_delta': total_gpu_delta,
            'nodes': {node_id: {
                'type': data.node_type,
                'duration': data.duration,
                'memory_delta': data.memory_delta,
                'gpu_delta': data.gpu_memory_delta,
                'success': data.success
            } for node_id, data in nodes_data.items()}
        }
    
    def get_all_data(self) -> Dict[str, Any]:
        """获取所有监控数据"""
        return {
            prompt_id: self.get_prompt_summary(prompt_id)
            for prompt_id in self.monitoring_data.keys()
        }
    
    def clear_data(self, prompt_id: str = None):
        """清理数据"""
        if prompt_id:
            if prompt_id in self.monitoring_data:
                del self.monitoring_data[prompt_id]
        else:
            self.monitoring_data.clear()
    
    def enable(self):
        """启用监控"""
        self.enabled = True
        logging.info("🔍 执行引擎监控已启用")
    
    def disable(self):
        """禁用监控"""
        self.enabled = False
        logging.info("🔍 执行引擎监控已禁用")

# 全局监控器实例
global_monitor = ExecutionEngineMonitor()

def get_monitor() -> ExecutionEngineMonitor:
    """获取全局监控器"""
    return global_monitor

