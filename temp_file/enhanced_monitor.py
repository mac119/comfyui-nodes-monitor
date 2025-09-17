"""
ComfyUI 增强版资源监控系统
支持将监控数据写入单独的日志文件
"""

import time
import psutil
import torch
import json
import logging
import csv
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from comfy_execution.utils import get_executing_context

@dataclass
class NodeResourceData:
    """节点资源数据"""
    timestamp: str
    prompt_id: str
    node_id: str
    node_type: str
    node_name: str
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
    start_gpu_percent: float
    end_gpu_percent: float
    peak_gpu_percent: float
    success: bool
    error_message: Optional[str] = None

class EnhancedExecutionMonitor:
    """增强版执行引擎监控器"""
    
    def __init__(self, log_dir: str = "monitoring_logs"):
        self.monitoring_data: Dict[str, Dict[str, NodeResourceData]] = {}
        self.current_node_data: Dict[str, Any] = {}
        self.enabled = True
        
        # 设置日志目录
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # 设置文件日志
        self._setup_file_logging()
        
        # 设置CSV日志
        self._setup_csv_logging()
        
    def _setup_file_logging(self):
        """设置文件日志"""
        # 创建文件日志处理器
        log_file = self.log_dir / f"comfyui_monitoring_{datetime.now().strftime('%Y%m%d')}.log"
        
        # 创建专门的日志记录器
        self.file_logger = logging.getLogger('comfyui_monitoring')
        self.file_logger.setLevel(logging.INFO)
        
        # 清除现有处理器
        self.file_logger.handlers.clear()
        
        # 创建文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # 创建格式器
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        # 添加处理器
        self.file_logger.addHandler(file_handler)
        
        # 防止日志传播到根日志记录器
        self.file_logger.propagate = False
        
        print(f"📝 监控日志文件: {log_file}")
    
    def _setup_csv_logging(self):
        """设置CSV日志"""
        self.csv_file = self.log_dir / f"comfyui_monitoring_{datetime.now().strftime('%Y%m%d')}.csv"
        
        # 检查CSV文件是否存在，如果不存在则创建表头
        if not self.csv_file.exists():
            with open(self.csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([
                    'timestamp', 'prompt_id', 'node_id', 'node_type', 'node_name',
                    'start_time', 'end_time', 'duration', 'start_memory', 'end_memory',
                    'memory_delta', 'start_gpu_memory', 'end_gpu_memory', 'gpu_memory_delta',
                    'start_cpu_percent', 'end_cpu_percent', 'peak_cpu_percent',
                    'start_gpu_percent', 'end_gpu_percent', 'peak_gpu_percent',
                    'success', 'error_message'
                ])
        else:
            # 如果文件存在但没有表头，添加表头
            with open(self.csv_file, 'r', encoding='utf-8') as f:
                first_line = f.readline().strip()
                if not first_line.startswith('timestamp'):
                    # 文件没有表头，需要添加
                    with open(self.csv_file, 'r', encoding='utf-8') as f_read:
                        content = f_read.read()
                    with open(self.csv_file, 'w', newline='', encoding='utf-8') as f_write:
                        writer = csv.writer(f_write)
                        writer.writerow([
                            'timestamp', 'prompt_id', 'node_id', 'node_type', 'node_name',
                            'start_time', 'end_time', 'duration', 'start_memory', 'end_memory',
                            'memory_delta', 'start_gpu_memory', 'end_gpu_memory', 'gpu_memory_delta',
                            'start_cpu_percent', 'end_cpu_percent', 'peak_cpu_percent',
                            'start_gpu_percent', 'end_gpu_percent', 'peak_gpu_percent',
                            'success', 'error_message'
                        ])
                        f_write.write(content)
        
        print(f"📊 CSV日志文件: {self.csv_file}")
    
    def start_node_monitoring(self, node_id: str, node_type: str, prompt_id: str, node_name: str = None):
        """开始监控节点"""
        if not self.enabled:
            return
            
        # 如果没有提供节点名称，使用节点类型
        if node_name is None:
            node_name = node_type
            
        # 记录开始状态
        self.current_node_data[node_id] = {
            'node_type': node_type,
            'node_name': node_name,
            'prompt_id': prompt_id,
            'start_time': time.time(),
            'start_memory': self._get_memory_usage(),
            'start_gpu_memory': self._get_gpu_memory_usage(),
            'start_cpu_percent': psutil.cpu_percent(),
            'peak_cpu_percent': 0,
            'start_gpu_percent': self._get_gpu_utilization(),
            'peak_gpu_percent': 0
        }
        
        # 记录到文件日志
        self.file_logger.info(f"START | {prompt_id} | {node_id} | {node_type} | {node_name}")
        
        print(f"🔍 开始监控节点: {node_name} ({node_type}) [ID: {node_id}]")
    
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
        end_gpu_percent = self._get_gpu_utilization()
        
        # 计算资源消耗
        duration = end_time - data['start_time']
        memory_delta = end_memory - data['start_memory']
        gpu_memory_delta = end_gpu_memory - data['start_gpu_memory']
        
        # 创建资源数据对象
        resource_data = NodeResourceData(
            timestamp=datetime.now().isoformat(),
            prompt_id=data['prompt_id'],
            node_id=node_id,
            node_type=data['node_type'],
            node_name=data['node_name'],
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
            start_gpu_percent=data['start_gpu_percent'],
            end_gpu_percent=end_gpu_percent,
            peak_gpu_percent=data['peak_gpu_percent'],
            success=success,
            error_message=error_message
        )
        
        # 存储数据
        if data['prompt_id'] not in self.monitoring_data:
            self.monitoring_data[data['prompt_id']] = {}
        
        self.monitoring_data[data['prompt_id']][node_id] = resource_data
        
        # 记录到文件日志
        self._log_to_file(resource_data)
        
        # 记录到CSV文件
        self._log_to_csv(resource_data)
        
        # 记录到控制台
        self._log_to_console(resource_data)
        
        # 清理当前数据
        del self.current_node_data[node_id]
    
    def _log_to_file(self, data: NodeResourceData):
        """记录到文件日志"""
        status = "SUCCESS" if data.success else "FAILED"
        
        self.file_logger.info(
            f"END | {data.prompt_id} | {data.node_id} | {data.node_type} | {data.node_name} | "
            f"{status} | {data.duration:.2f}s | {data.memory_delta / (1024**2):.2f}MB | "
            f"{data.gpu_memory_delta / (1024**2):.2f}MB | {data.end_cpu_percent:.1f}% | "
            f"{data.peak_cpu_percent:.1f}% | {data.end_gpu_percent:.1f}% | {data.peak_gpu_percent:.1f}%"
        )
        
        if not data.success and data.error_message:
            self.file_logger.error(f"ERROR | {data.prompt_id} | {data.node_id} | {data.error_message}")
    
    def _log_to_csv(self, data: NodeResourceData):
        """记录到CSV文件"""
        with open(self.csv_file, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow([
                data.timestamp,
                data.prompt_id,
                data.node_id,
                data.node_type,
                data.node_name,
                data.start_time,
                data.end_time,
                data.duration,
                data.start_memory,
                data.end_memory,
                data.memory_delta,
                data.start_gpu_memory,
                data.end_gpu_memory,
                data.gpu_memory_delta,
                data.start_cpu_percent,
                data.end_cpu_percent,
                data.peak_cpu_percent,
                data.start_gpu_percent,
                data.end_gpu_percent,
                data.peak_gpu_percent,
                data.success,
                data.error_message or ""
            ])
    
    def _log_to_console(self, data: NodeResourceData):
        """记录到控制台"""
        status = "✅" if data.success else "❌"
        
        print(f"{status} 节点资源消耗 - {data.node_name} ({data.node_type}) [ID: {data.node_id}]:")
        print(f"  执行时间: {data.duration:.2f} 秒")
        print(f"  内存变化: {data.memory_delta / (1024**2):.2f} MB")
        print(f"  GPU内存变化: {data.gpu_memory_delta / (1024**2):.2f} MB")
        print(f"  CPU使用率: {data.end_cpu_percent:.1f}%")
        print(f"  峰值CPU: {data.peak_cpu_percent:.1f}%")
        print(f"  GPU使用率: {data.end_gpu_percent:.1f}%")
        print(f"  峰值GPU: {data.peak_gpu_percent:.1f}%")
        print(f"  GPU利用率: {data.end_gpu_percent:.1f}%")
        print(f"  峰值GPU利用率: {data.peak_gpu_percent:.1f}%")
        print(f"  GPU开始利用率: {data.start_gpu_percent:.1f}%")
        print(f"  GPU结束利用率: {data.end_gpu_percent:.1f}%")
        print(f"  GPU利用率变化: {data.gpu_memory_delta / (1024**2):.2f} MB")
        
        if not data.success and data.error_message:
            print(f"  错误信息: {data.error_message}")
    
    def update_peak_cpu(self, node_id: str):
        """更新峰值CPU使用率"""
        if node_id in self.current_node_data:
            current_cpu = psutil.cpu_percent()
            if current_cpu > self.current_node_data[node_id]['peak_cpu_percent']:
                self.current_node_data[node_id]['peak_cpu_percent'] = current_cpu
    
    def update_peak_gpu(self, node_id: str):
        """更新峰值GPU使用率"""
        if node_id in self.current_node_data:
            current_gpu = self._get_gpu_utilization()
            if current_gpu > self.current_node_data[node_id]['peak_gpu_percent']:
                self.current_node_data[node_id]['peak_gpu_percent'] = current_gpu
    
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
    
    def _get_gpu_utilization(self) -> float:
        """获取当前GPU利用率（百分比）"""
        try:
            if torch.cuda.is_available():
                # 使用nvidia-ml-py获取GPU利用率
                import pynvml
                pynvml.nvmlInit()
                handle = pynvml.nvmlDeviceGetHandleByIndex(0)
                utilization = pynvml.nvmlDeviceGetUtilizationRates(handle)
                return float(utilization.gpu)
            else:
                return 0.0
        except:
            return 0.0
    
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
                'name': data.node_name,
                'duration': data.duration,
                'memory_delta': data.memory_delta,
                'gpu_delta': data.gpu_memory_delta,
                'success': data.success
            } for node_id, data in nodes_data.items()}
        }
    
    def export_to_json(self, prompt_id: str = None) -> str:
        """导出数据到JSON文件"""
        if prompt_id:
            data = {prompt_id: self.get_prompt_summary(prompt_id)}
        else:
            data = {
                pid: self.get_prompt_summary(pid)
                for pid in self.monitoring_data.keys()
            }
        
        json_file = self.log_dir / f"comfyui_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"📄 JSON数据导出: {json_file}")
        return str(json_file)
    
    def get_log_files(self) -> Dict[str, str]:
        """获取日志文件路径"""
        return {
            'log_file': str(self.log_dir / f"comfyui_monitoring_{datetime.now().strftime('%Y%m%d')}.log"),
            'csv_file': str(self.csv_file),
            'log_dir': str(self.log_dir)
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
        print("🔍 增强版资源监控已启用")
    
    def disable(self):
        """禁用监控"""
        self.enabled = False
        print("🔍 增强版资源监控已禁用")

# 全局监控器实例
enhanced_monitor = EnhancedExecutionMonitor()

def get_enhanced_monitor() -> EnhancedExecutionMonitor:
    """获取增强版监控器"""
    return enhanced_monitor

