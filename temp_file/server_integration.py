"""
ComfyUI 服务器集成监控
通过修改server.py来集成监控功能
"""

import functools
import time
from custom_nodes.enhanced_monitor import get_enhanced_monitor

def patch_server():
    """修补ComfyUI服务器以添加监控功能"""
    try:
        # 导入server模块
        import server
        
        # 获取监控器
        monitor = get_enhanced_monitor()
        monitor.enable()
        
        # 修补PromptServer类的post_prompt方法
        if hasattr(server.PromptServer, 'post_prompt'):
            original_post_prompt = server.PromptServer.post_prompt
            
            @functools.wraps(original_post_prompt)
            async def patched_post_prompt(self, request):
                """修补后的post_prompt方法"""
                # 获取prompt_id
                import json
                data = await request.json()
                prompt_id = str(data.get("prompt_id", "unknown"))
                
                # 开始工作流监控
                monitor.start_node_monitoring(f"workflow_{prompt_id}", "Workflow", prompt_id, "Complete Workflow")
                
                try:
                    # 执行原始方法
                    result = await original_post_prompt(self, request)
                    
                    # 结束工作流监控
                    monitor.end_node_monitoring(f"workflow_{prompt_id}", success=True)
                    
                    return result
                    
                except Exception as e:
                    # 结束工作流监控（失败）
                    monitor.end_node_monitoring(f"workflow_{prompt_id}", success=False, error_message=str(e))
                    raise
            
            # 应用补丁
            server.PromptServer.post_prompt = patched_post_prompt
            print("✅ 服务器post_prompt方法修补成功")
        
        # 修补PromptServer类的execute_prompt方法
        if hasattr(server.PromptServer, 'execute_prompt'):
            original_execute_prompt = server.PromptServer.execute_prompt
            
            @functools.wraps(original_execute_prompt)
            async def patched_execute_prompt(self, prompt, prompt_id, extra_data={}, execute_outputs=[]):
                """修补后的execute_prompt方法"""
                # 开始工作流监控
                monitor.start_node_monitoring(f"workflow_{prompt_id}", "Workflow", prompt_id, "Complete Workflow")
                
                try:
                    # 执行原始方法
                    result = await original_execute_prompt(self, prompt, prompt_id, extra_data, execute_outputs)
                    
                    # 结束工作流监控
                    monitor.end_node_monitoring(f"workflow_{prompt_id}", success=True)
                    
                    return result
                    
                except Exception as e:
                    # 结束工作流监控（失败）
                    monitor.end_node_monitoring(f"workflow_{prompt_id}", success=False, error_message=str(e))
                    raise
            
            # 应用补丁
            server.PromptServer.execute_prompt = patched_execute_prompt
            print("✅ 服务器execute_prompt方法修补成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 服务器修补失败: {e}")
        return False

def apply_server_patch():
    """应用服务器补丁"""
    try:
        if patch_server():
            print("✅ 服务器监控补丁应用成功")
            return True
        else:
            print("❌ 服务器监控补丁应用失败")
            return False
    except Exception as e:
        print(f"❌ 服务器监控补丁应用异常: {e}")
        return False

