import time
import threading
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


class ChangeHandler(FileSystemEventHandler):
    def __init__(self, callback):
        super().__init__()
        self.callback = callback

    def on_created(self, event):
        if not event.is_directory:
            self.callback("created", event.src_path)

    def on_modified(self, event):
        if not event.is_directory:
            self.callback("modified", event.src_path)

    def on_deleted(self, event):
        if not event.is_directory:
            self.callback("deleted", event.src_path)


class RealTimeMonitor:
    def __init__(self, paths_to_watch):
        self.paths = paths_to_watch
        self.observer = Observer()
        self.event_handler = ChangeHandler(self._handle_event)
        self.running = False
        self.thread = None

    def _handle_event(self, event_type, path):
        print(f"[{time.ctime()}] {event_type.upper()}: {path}")

    def start(self):
        for path in self.paths:
            self.observer.schedule(self.event_handler, path, recursive=True)

        self.observer.start()
        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def _run(self):
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.running = False
        self.observer.stop()
        self.observer.join()
