"""
简单的 Prompt ID 获取示例
展示如何在不同场景下获取 prompt_id
"""

import uuid
import time
import logging
from comfy_execution.utils import get_executing_context

def get_prompt_id_examples():
    """获取 prompt_id 的各种方法示例"""
    
    print("=== Prompt ID 获取方法示例 ===\n")
    
    # 方法1: 在节点中获取当前执行的 prompt_id
    def example_in_node():
        """在节点函数中获取 prompt_id"""
        print("1. 在节点函数中获取 prompt_id:")
        
        # 获取当前执行上下文
        context = get_executing_context()
        
        if context:
            prompt_id = context.prompt_id
            node_id = context.node_id
            print(f"   当前 prompt_id: {prompt_id}")
            print(f"   当前 node_id: {node_id}")
        else:
            print("   没有执行上下文（可能不在节点执行中）")
        
        return context.prompt_id if context else None
    
    # 方法2: 生成新的 prompt_id
    def example_generate_new():
        """生成新的 prompt_id"""
        print("\n2. 生成新的 prompt_id:")
        
        # 使用UUID生成
        prompt_id_uuid = str(uuid.uuid4())
        print(f"   UUID方式: {prompt_id_uuid}")
        
        # 使用时间戳生成
        timestamp = int(time.time())
        prompt_id_timestamp = f"workflow_{timestamp}"
        print(f"   时间戳方式: {prompt_id_timestamp}")
        
        # 使用自定义前缀
        prompt_id_custom = f"my_workflow_{timestamp}_{uuid.uuid4().hex[:8]}"
        print(f"   自定义方式: {prompt_id_custom}")
        
        return prompt_id_custom
    
    # 方法3: 从工作流JSON中获取
    def example_from_workflow():
        """从工作流JSON中获取 prompt_id"""
        print("\n3. 从工作流JSON中获取 prompt_id:")
        
        # 模拟工作流JSON
        workflow_json = {
            "1": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": 12345,
                    "steps": 20
                }
            }
        }
        
        # 在ComfyUI中，prompt_id通常在请求中传递
        request_data = {
            "prompt": workflow_json,
            "prompt_id": "user_defined_workflow_001",  # 用户定义的ID
            "extra_data": {}
        }
        
        prompt_id = request_data.get("prompt_id")
        print(f"   从请求中获取: {prompt_id}")
        
        return prompt_id
    
    # 方法4: 在API中获取
    def example_in_api():
        """在API端点中获取 prompt_id"""
        print("\n4. 在API端点中获取 prompt_id:")
        
        # 模拟API请求处理
        def handle_prompt_request(json_data):
            prompt_id = json_data.get("prompt_id")
            
            if not prompt_id:
                # 如果没有提供，自动生成
                prompt_id = str(uuid.uuid4())
                print(f"   自动生成 prompt_id: {prompt_id}")
            else:
                print(f"   使用提供的 prompt_id: {prompt_id}")
            
            return prompt_id
        
        # 测试
        test_data1 = {"prompt": {}, "prompt_id": "test_001"}
        test_data2 = {"prompt": {}}  # 没有提供prompt_id
        
        handle_prompt_request(test_data1)
        handle_prompt_request(test_data2)
    
    # 执行示例
    current_id = example_in_node()
    new_id = example_generate_new()
    workflow_id = example_from_workflow()
    example_in_api()
    
    print(f"\n=== 总结 ===")
    print(f"当前执行中的 prompt_id: {current_id}")
    print(f"新生成的 prompt_id: {new_id}")
    print(f"工作流中的 prompt_id: {workflow_id}")

# 实际使用示例
class ExampleNode:
    """示例节点类"""
    
    def process_with_prompt_id(self, input_data):
        """在节点处理中获取和使用 prompt_id"""
        
        # 获取当前 prompt_id
        context = get_executing_context()
        if context:
            prompt_id = context.prompt_id
            node_id = context.node_id
            
            print(f"处理节点 {node_id} 在工作流 {prompt_id} 中")
            
            # 使用 prompt_id 进行资源监控
            self.monitor_resources(prompt_id, node_id)
            
            # 处理数据
            result = self.process_data(input_data)
            
            return result
        else:
            print("无法获取执行上下文")
            return input_data
    
    def monitor_resources(self, prompt_id, node_id):
        """使用 prompt_id 进行资源监控"""
        print(f"开始监控资源 - 工作流: {prompt_id}, 节点: {node_id}")
        
        # 这里可以添加实际的资源监控逻辑
        # 例如：记录开始时间、内存使用等
        
    def process_data(self, data):
        """处理数据"""
        # 模拟数据处理
        time.sleep(0.1)
        return data

if __name__ == "__main__":
    # 运行示例
    get_prompt_id_examples()
    
    # 测试节点示例
    print("\n=== 节点示例测试 ===")
    node = ExampleNode()
    
    # 模拟在有执行上下文的情况下调用
    # 注意：这个示例在直接运行时不会有执行上下文
    result = node.process_with_prompt_id([1, 2, 3, 4])
    print(f"处理结果: {result}")
