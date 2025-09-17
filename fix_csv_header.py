#!/usr/bin/env python3
"""
修复CSV文件表头
"""

import os
import csv
from pathlib import Path

def fix_csv_header():
    """修复CSV文件表头"""
    print("🔧 修复CSV文件表头...")
    
    # 查找CSV文件
    log_dir = Path("monitoring_logs")
    if not log_dir.exists():
        print("❌ 日志目录不存在")
        return False
    
    csv_files = list(log_dir.glob("*.csv"))
    if not csv_files:
        print("❌ 没有找到CSV文件")
        return False
    
    for csv_file in csv_files:
        print(f"📁 处理文件: {csv_file}")
        
        try:
            # 读取文件内容
            with open(csv_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # 检查是否有表头
            first_line = content.split('\n')[0].strip()
            if first_line.startswith('timestamp'):
                print(f"✅ {csv_file.name} 已有表头")
                continue
            
            # 备份原文件
            backup_file = csv_file.with_suffix('.csv.backup')
            with open(backup_file, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"📄 已备份到: {backup_file}")
            
            # 添加表头
            header = [
                'timestamp', 'prompt_id', 'node_id', 'node_type', 'node_name',
                'start_time', 'end_time', 'duration', 'start_memory', 'end_memory',
                'memory_delta', 'start_gpu_memory', 'end_gpu_memory', 'gpu_memory_delta',
                'start_cpu_percent', 'end_cpu_percent', 'peak_cpu_percent',
                'start_gpu_percent', 'end_gpu_percent', 'peak_gpu_percent',
                'success', 'error_message'
            ]
            
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(header)
                f.write(content)
            
            print(f"✅ {csv_file.name} 表头修复成功")
            
        except Exception as e:
            print(f"❌ 修复 {csv_file.name} 失败: {e}")
            return False
    
    print("\n🎉 CSV文件表头修复完成！")
    return True

def main():
    """主函数"""
    print("🚀 CSV文件表头修复工具\n")
    
    if fix_csv_header():
        print("\n✅ 修复成功！")
        print("\n📋 现在CSV文件包含以下字段:")
        print("  - timestamp: 时间戳")
        print("  - prompt_id: 工作流ID")
        print("  - node_id: 节点ID")
        print("  - node_type: 节点类型")
        print("  - node_name: 节点名称")
        print("  - start_time: 开始时间")
        print("  - end_time: 结束时间")
        print("  - duration: 执行时间")
        print("  - start_memory: 开始内存")
        print("  - end_memory: 结束内存")
        print("  - memory_delta: 内存变化")
        print("  - start_gpu_memory: 开始GPU内存")
        print("  - end_gpu_memory: 结束GPU内存")
        print("  - gpu_memory_delta: GPU内存变化")
        print("  - start_cpu_percent: 开始CPU使用率")
        print("  - end_cpu_percent: 结束CPU使用率")
        print("  - peak_cpu_percent: 峰值CPU使用率")
        print("  - start_gpu_percent: 开始GPU利用率")
        print("  - end_gpu_percent: 结束GPU利用率")
        print("  - peak_gpu_percent: 峰值GPU利用率")
        print("  - success: 是否成功")
        print("  - error_message: 错误信息")
    else:
        print("\n❌ 修复失败")

if __name__ == "__main__":
    main()
