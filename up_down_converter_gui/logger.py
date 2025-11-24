# logger.py
import logging

# Global logger
gui_logger = logging.getLogger("GUI_LOGGER")
gui_logger.setLevel(logging.DEBUG)

# This handler will be attached by the GUI at runtime
_text_widget_handler = None


def add_text_widget_handler(text_widget):
    """
    Attach a handler so all logs write into the GUI log window.
    """
    global _text_widget_handler

    class TextHandler(logging.Handler):
        def emit(self, record):
            msg = self.format(record)
            try:
                text_widget.configure(state="normal")
                text_widget.insert("end", msg + "\n")
                text_widget.configure(state="disabled")
                text_widget.see("end")
            except Exception:
                pass

    _text_widget_handler = TextHandler()
    _text_widget_handler.setFormatter(logging.Formatter("%(message)s"))
    gui_logger.addHandler(_text_widget_handler)


def log(msg):
    """Simple wrapper used by other modules."""
    gui_logger.info(msg)
