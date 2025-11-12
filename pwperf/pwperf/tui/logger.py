"""TUI 日志模块 - 用于调试和问题定位"""
import logging
import os
from datetime import datetime
from pathlib import Path


class TUILogger:
    """TUI 专用日志记录器"""
    
    def __init__(self, log_dir: str = "logs", enable: bool = True):
        """初始化日志记录器
        
        Args:
            log_dir: 日志目录
            enable: 是否启用日志
        """
        self.enable = enable
        if not enable:
            return
        
        # 创建日志目录
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # 创建日志文件名（带时间戳）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = self.log_dir / f"tui_{timestamp}.log"
        
        # 配置日志记录器
        self.logger = logging.getLogger("pwperf.tui")
        self.logger.setLevel(logging.DEBUG)
        
        # 清除已有的处理器
        self.logger.handlers.clear()
        
        # 文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # 日志格式
        formatter = logging.Formatter(
            '%(asctime)s.%(msecs)03d [%(levelname)s] %(name)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        
        self.logger.info("=" * 60)
        self.logger.info("TUI Logger 初始化完成")
        self.logger.info(f"日志文件: {log_file}")
        self.logger.info("=" * 60)
    
    def debug(self, msg: str):
        """调试日志"""
        if self.enable:
            self.logger.debug(msg)
    
    def info(self, msg: str):
        """信息日志"""
        if self.enable:
            self.logger.info(msg)
    
    def warning(self, msg: str):
        """警告日志"""
        if self.enable:
            self.logger.warning(msg)
    
    def error(self, msg: str):
        """错误日志"""
        if self.enable:
            self.logger.error(msg)
    
    def exception(self, msg: str):
        """异常日志（包含堆栈）"""
        if self.enable:
            self.logger.exception(msg)


# 全局日志实例
_global_logger = None


def get_logger(log_dir: str = "logs", enable: bool = True) -> TUILogger:
    """获取全局日志实例
    
    Args:
        log_dir: 日志目录
        enable: 是否启用日志
    
    Returns:
        TUILogger 实例
    """
    global _global_logger
    if _global_logger is None:
        _global_logger = TUILogger(log_dir=log_dir, enable=enable)
    return _global_logger

