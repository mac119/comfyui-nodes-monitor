"""
ComfyUI 资源监控API
提供REST API接口查看监控数据
"""

import json
from aiohttp import web
from custom_nodes.execution_engine_monitor import get_monitor

class MonitoringAPI:
    """监控API类"""
    
    def __init__(self, prompt_server):
        self.prompt_server = prompt_server
        self.routes = web.RouteTableDef()
        self._setup_routes()
    
    def _setup_routes(self):
        """设置路由"""
        
        @self.routes.get("/monitor/status")
        async def get_status(request):
            """获取监控状态"""
            monitor = get_monitor()
            return web.json_response({
                "enabled": monitor.enabled,
                "total_prompts": len(monitor.monitoring_data),
                "total_nodes": sum(len(nodes) for nodes in monitor.monitoring_data.values())
            })
        
        @self.routes.get("/monitor/data")
        async def get_all_data(request):
            """获取所有监控数据"""
            monitor = get_monitor()
            data = monitor.get_all_data()
            return web.json_response(data)
        
        @self.routes.get("/monitor/prompt/{prompt_id}")
        async def get_prompt_data(request):
            """获取特定工作流的监控数据"""
            prompt_id = request.match_info['prompt_id']
            monitor = get_monitor()
            data = monitor.get_prompt_summary(prompt_id)
            return web.json_response(data)
        
        @self.routes.get("/monitor/summary")
        async def get_summary(request):
            """获取监控摘要"""
            monitor = get_monitor()
            all_data = monitor.get_all_data()
            
            # 计算总体统计
            total_prompts = len(all_data)
            total_nodes = sum(data.get('total_nodes', 0) for data in all_data.values())
            successful_nodes = sum(data.get('successful_nodes', 0) for data in all_data.values())
            failed_nodes = sum(data.get('failed_nodes', 0) for data in all_data.values())
            total_duration = sum(data.get('total_duration', 0) for data in all_data.values())
            total_memory_delta = sum(data.get('total_memory_delta', 0) for data in all_data.values())
            total_gpu_delta = sum(data.get('total_gpu_delta', 0) for data in all_data.values())
            
            summary = {
                "total_prompts": total_prompts,
                "total_nodes": total_nodes,
                "successful_nodes": successful_nodes,
                "failed_nodes": failed_nodes,
                "success_rate": (successful_nodes / total_nodes * 100) if total_nodes > 0 else 0,
                "total_duration": total_duration,
                "average_duration": total_duration / total_prompts if total_prompts > 0 else 0,
                "total_memory_delta_mb": total_memory_delta / (1024**2),
                "total_gpu_delta_mb": total_gpu_delta / (1024**2),
                "recent_prompts": list(all_data.keys())[-10:]  # 最近10个工作流
            }
            
            return web.json_response(summary)
        
        @self.routes.post("/monitor/clear")
        async def clear_data(request):
            """清理监控数据"""
            data = await request.json()
            prompt_id = data.get('prompt_id')
            
            monitor = get_monitor()
            monitor.clear_data(prompt_id)
            
            return web.json_response({"status": "success"})
        
        @self.routes.post("/monitor/enable")
        async def enable_monitoring(request):
            """启用监控"""
            monitor = get_monitor()
            monitor.enable()
            return web.json_response({"status": "success", "enabled": True})
        
        @self.routes.post("/monitor/disable")
        async def disable_monitoring(request):
            """禁用监控"""
            monitor = get_monitor()
            monitor.disable()
            return web.json_response({"status": "success", "enabled": False})
        
        @self.routes.get("/monitor/nodes/{node_type}")
        async def get_nodes_by_type(request):
            """根据节点类型获取监控数据"""
            node_type = request.match_info['node_type']
            monitor = get_monitor()
            
            # 收集所有该类型的节点数据
            nodes_data = []
            for prompt_id, prompt_data in monitor.monitoring_data.items():
                for node_id, node_data in prompt_data.items():
                    if node_data.node_type == node_type:
                        nodes_data.append({
                            "prompt_id": prompt_id,
                            "node_id": node_id,
                            "duration": node_data.duration,
                            "memory_delta": node_data.memory_delta,
                            "gpu_delta": node_data.gpu_memory_delta,
                            "success": node_data.success
                        })
            
            return web.json_response(nodes_data)

def register_monitoring_api(prompt_server):
    """注册监控API到ComfyUI服务器"""
    try:
        api = MonitoringAPI(prompt_server)
        prompt_server.app.add_routes(api.routes)
        print("✅ 监控API注册成功")
        return True
    except Exception as e:
        print(f"❌ 监控API注册失败: {e}")
        return False

