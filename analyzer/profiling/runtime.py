import time
import psutil
import threading
from typing import Callable, Any
from functools import wraps
from analyzer.models import ProfilingMetrics

class Profiler:
    """Utility to profile function execution for CPU and Memory usage."""
    
    def __init__(self):
        self.keep_running = False
        self.max_memory = 0.0
        self.cpu_samples = []
    
    def _monitor(self, pid: int):
        try:
            process = psutil.Process(pid)
            while self.keep_running:
                # Memory (RSS) in MB
                mem_info = process.memory_info()
                mem_mb = mem_info.rss / (1024 * 1024)
                if mem_mb > self.max_memory:
                    self.max_memory = mem_mb
                
                # CPU Percent
                cpu_p = process.cpu_percent(interval=0.1)
                self.cpu_samples.append(cpu_p)
                
                time.sleep(0.1)
        except psutil.NoSuchProcess:
            pass
            
    def profile_function(self, func: Callable, *args, **kwargs) -> tuple[Any, ProfilingMetrics]:
        self.keep_running = True
        self.max_memory = 0.0
        self.cpu_samples = []
        
        # Start monitoring thread
        monitor_thread = threading.Thread(target=self._monitor, args=(psutil.Process().pid,))
        monitor_thread.start()
        
        start_time = time.time()
        try:
            result = func(*args, **kwargs)
        finally:
            self.keep_running = False
            monitor_thread.join()
            end_time = time.time()
            
        avg_cpu = sum(self.cpu_samples) / len(self.cpu_samples) if self.cpu_samples else 0.0
            
        metrics = ProfilingMetrics(
            max_memory_mb=self.max_memory,
            avg_cpu_percent=avg_cpu,
            execution_time_sec=end_time - start_time
        )
        return result, metrics

def profile(func):
    """Decorator to easily profile a function and print metrics."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        profiler = Profiler()
        result, metrics = profiler.profile_function(func, *args, **kwargs)
        print(f"--- Profiling {func.__name__} ---")
        print(f"Time: {metrics.execution_time_sec:.4f}s")
        print(f"Max Mem: {metrics.max_memory_mb:.2f}MB")
        print(f"Avg CPU: {metrics.avg_cpu_percent:.2f}%")
        return result
    return wrapper
