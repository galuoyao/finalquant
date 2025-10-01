"""
事件驱动引擎
"""

from queue import Queue
from threading import Thread

class EventEngine:
    """
    协调所有事件
    """
    def __init__(self):
        self._queue = Queue()
        self._active = False
        self._thread = Thread(target=self._run)
        self._handlers = {}

    def _run(self):
        """运行引擎"""
        while self._active:
            try:
                event = self._queue.get(block=True, timeout=1)
                self._process(event)
            except Empty:
                pass

    def _process(self, event):
        """处理事件"""
        if event.type in self._handlers:
            for handler in self._handlers[event.type]:
                handler(event)

    def start(self):
        """启动引擎"""
        self._active = True
        self._thread.start()

    def stop(self):
        """停止引擎"""
        self._active = False
        self._thread.join()

    def put(self, event):
        """向事件队列中添加事件"""
        self._queue.put(event)

    def register(self, type, handler):
        """注册事件处理函数"""
        if type not in self._handlers:
            self._handlers[type] = []
        self._handlers[type].append(handler)

    def unregister(self, type, handler):
        """注销事件处理函数"""
        if type in self._handlers:
            if handler in self._handlers[type]:
                self._handlers[type].remove(handler)
            if not self._handlers[type]:
                del self._handlers[type]