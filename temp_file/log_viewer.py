"""
ComfyUI 监控日志查看器
用于查看和分析监控日志数据
"""

import pandas as pd
import json
import os
from pathlib import Path
from datetime import datetime
import argparse

class LogViewer:
    """日志查看器"""
    
    def __init__(self, log_dir: str = "monitoring_logs"):
        self.log_dir = Path(log_dir)
    
    def list_log_files(self):
        """列出所有日志文件"""
        if not self.log_dir.exists():
            print("❌ 日志目录不存在")
            return []
        
        log_files = []
        for file in self.log_dir.glob("*.log"):
            log_files.append(file)
        
        csv_files = []
        for file in self.log_dir.glob("*.csv"):
            csv_files.append(file)
        
        json_files = []
        for file in self.log_dir.glob("*.json"):
            json_files.append(file)
        
        print("📁 日志文件列表:")
        print(f"  📝 日志文件: {len(log_files)} 个")
        for file in log_files:
            size = file.stat().st_size / 1024  # KB
            print(f"    - {file.name} ({size:.1f} KB)")
        
        print(f"  📊 CSV文件: {len(csv_files)} 个")
        for file in csv_files:
            size = file.stat().st_size / 1024  # KB
            print(f"    - {file.name} ({size:.1f} KB)")
        
        print(f"  📄 JSON文件: {len(json_files)} 个")
        for file in json_files:
            size = file.stat().st_size / 1024  # KB
            print(f"    - {file.name} ({size:.1f} KB)")
        
        return log_files, csv_files, json_files
    
    def view_csv_data(self, csv_file: str = None):
        """查看CSV数据"""
        if csv_file is None:
            csv_files = list(self.log_dir.glob("*.csv"))
            if not csv_files:
                print("❌ 没有找到CSV文件")
                return
            csv_file = csv_files[-1]  # 使用最新的文件
        
        csv_path = Path(csv_file)
        if not csv_path.exists():
            print(f"❌ CSV文件不存在: {csv_path}")
            return
        
        try:
            # 读取CSV数据
            df = pd.read_csv(csv_path)
            
            print(f"📊 CSV数据概览: {csv_path.name}")
            print(f"  总记录数: {len(df)}")
            print(f"  列数: {len(df.columns)}")
            print()
            
            # 显示列信息
            print("📋 列信息:")
            for i, col in enumerate(df.columns):
                print(f"  {i+1:2d}. {col}")
            print()
            
            # 显示前几条记录
            print("📝 前5条记录:")
            print(df.head().to_string(index=False))
            print()
            
            # 统计信息
            if len(df) > 0:
                print("📈 统计信息:")
                print(f"  总执行时间: {df['duration'].sum():.2f} 秒")
                print(f"  平均执行时间: {df['duration'].mean():.2f} 秒")
                print(f"  最大执行时间: {df['duration'].max():.2f} 秒")
                print(f"  总内存变化: {df['memory_delta'].sum() / (1024**2):.2f} MB")
                print(f"  总GPU内存变化: {df['gpu_memory_delta'].sum() / (1024**2):.2f} MB")
                print(f"  成功节点数: {df['success'].sum()}")
                print(f"  失败节点数: {len(df) - df['success'].sum()}")
                print(f"  成功率: {df['success'].mean() * 100:.1f}%")
            
        except Exception as e:
            print(f"❌ 读取CSV文件失败: {e}")
    
    def view_node_performance(self, csv_file: str = None):
        """查看节点性能分析"""
        if csv_file is None:
            csv_files = list(self.log_dir.glob("*.csv"))
            if not csv_files:
                print("❌ 没有找到CSV文件")
                return
            csv_file = csv_files[-1]
        
        csv_path = Path(csv_file)
        if not csv_path.exists():
            print(f"❌ CSV文件不存在: {csv_path}")
            return
        
        try:
            df = pd.read_csv(csv_path)
            
            print("🚀 节点性能分析:")
            print()
            
            # 按节点类型分组分析
            node_stats = df.groupby('node_type').agg({
                'duration': ['count', 'mean', 'sum', 'max'],
                'memory_delta': ['mean', 'sum'],
                'gpu_memory_delta': ['mean', 'sum'],
                'success': 'mean'
            }).round(2)
            
            print("📊 按节点类型统计:")
            print(node_stats.to_string())
            print()
            
            # 最耗时的节点
            print("⏱️  最耗时的节点 (前10个):")
            top_duration = df.nlargest(10, 'duration')[['node_type', 'node_name', 'duration', 'memory_delta', 'gpu_memory_delta']]
            print(top_duration.to_string(index=False))
            print()
            
            # 最耗内存的节点
            print("💾 最耗内存的节点 (前10个):")
            top_memory = df.nlargest(10, 'memory_delta')[['node_type', 'node_name', 'duration', 'memory_delta', 'gpu_memory_delta']]
            print(top_memory.to_string(index=False))
            print()
            
            # 失败的节点
            failed_nodes = df[df['success'] == False]
            if len(failed_nodes) > 0:
                print("❌ 失败的节点:")
                print(failed_nodes[['node_type', 'node_name', 'duration', 'error_message']].to_string(index=False))
                print()
            
        except Exception as e:
            print(f"❌ 分析失败: {e}")
    
    def export_summary(self, csv_file: str = None, output_file: str = None):
        """导出摘要报告"""
        if csv_file is None:
            csv_files = list(self.log_dir.glob("*.csv"))
            if not csv_files:
                print("❌ 没有找到CSV文件")
                return
            csv_file = csv_files[-1]
        
        csv_path = Path(csv_file)
        if not csv_path.exists():
            print(f"❌ CSV文件不存在: {csv_path}")
            return
        
        if output_file is None:
            output_file = self.log_dir / f"summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        try:
            df = pd.read_csv(csv_path)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write("ComfyUI 监控数据摘要报告\n")
                f.write("=" * 50 + "\n\n")
                
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"数据文件: {csv_path.name}\n")
                f.write(f"总记录数: {len(df)}\n\n")
                
                # 总体统计
                f.write("总体统计:\n")
                f.write(f"  总执行时间: {df['duration'].sum():.2f} 秒\n")
                f.write(f"  平均执行时间: {df['duration'].mean():.2f} 秒\n")
                f.write(f"  最大执行时间: {df['duration'].max():.2f} 秒\n")
                f.write(f"  总内存变化: {df['memory_delta'].sum() / (1024**2):.2f} MB\n")
                f.write(f"  总GPU内存变化: {df['gpu_memory_delta'].sum() / (1024**2):.2f} MB\n")
                f.write(f"  成功节点数: {df['success'].sum()}\n")
                f.write(f"  失败节点数: {len(df) - df['success'].sum()}\n")
                f.write(f"  成功率: {df['success'].mean() * 100:.1f}%\n\n")
                
                # 节点类型统计
                f.write("按节点类型统计:\n")
                node_stats = df.groupby('node_type').agg({
                    'duration': ['count', 'mean', 'sum'],
                    'memory_delta': 'mean',
                    'gpu_memory_delta': 'mean',
                    'success': 'mean'
                }).round(2)
                f.write(node_stats.to_string())
                f.write("\n\n")
                
                # 最耗时的节点
                f.write("最耗时的节点 (前10个):\n")
                top_duration = df.nlargest(10, 'duration')[['node_type', 'node_name', 'duration', 'memory_delta', 'gpu_memory_delta']]
                f.write(top_duration.to_string(index=False))
                f.write("\n\n")
                
                # 失败的节点
                failed_nodes = df[df['success'] == False]
                if len(failed_nodes) > 0:
                    f.write("失败的节点:\n")
                    f.write(failed_nodes[['node_type', 'node_name', 'duration', 'error_message']].to_string(index=False))
                    f.write("\n")
            
            print(f"📄 摘要报告已导出: {output_file}")
            
        except Exception as e:
            print(f"❌ 导出失败: {e}")

def main():
    """主函数"""
    parser = argparse.ArgumentParser(description="ComfyUI 监控日志查看器")
    parser.add_argument("--log-dir", default="monitoring_logs", help="日志目录路径")
    parser.add_argument("--csv-file", help="指定CSV文件")
    parser.add_argument("--action", choices=["list", "view", "analyze", "export"], 
                       default="list", help="操作类型")
    parser.add_argument("--output", help="输出文件路径")
    
    args = parser.parse_args()
    
    viewer = LogViewer(args.log_dir)
    
    if args.action == "list":
        viewer.list_log_files()
    elif args.action == "view":
        viewer.view_csv_data(args.csv_file)
    elif args.action == "analyze":
        viewer.view_node_performance(args.csv_file)
    elif args.action == "export":
        viewer.export_summary(args.csv_file, args.output)

if __name__ == "__main__":
    main()

