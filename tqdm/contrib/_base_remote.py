"""
Common base for remote-reporting tqdm backends (Slack, Telegram, Discord).
"""
from ..auto import tqdm as tqdm_auto

__all__ = ['tqdm_remote']


class tqdm_remote(tqdm_auto):
    """
    Base class for tqdm backends that report to remote messaging APIs.

    Subclasses must set `self._remote_io` to an object with a `write(s)` method,
    and optionally a `delete()` method for cleanup on close when `leave=False`.
    """

    def display(self, **kwargs):
        super().display(**kwargs)
        fmt = self.format_dict
        if fmt.get('bar_format', None):
            fmt['bar_format'] = fmt['bar_format'].replace(
                '<bar/>', '{bar:10u}').replace('{bar}', '{bar:10u}')
        else:
            fmt['bar_format'] = '{l_bar}{bar:10u}{r_bar}'
        self._format_remote(fmt)
        self._remote_io.write(self.format_meter(**fmt))

    def _format_remote(self, fmt):
        """Hook for subclasses to customize format dict before rendering."""

    def clear(self, *args, **kwargs):
        super().clear(*args, **kwargs)
        if not self.disable:
            self._remote_io.write("")

    def close(self):
        if self.disable:
            return
        super().close()
        if not (self.leave or (self.leave is None and self.pos == 0)):
            if hasattr(self._remote_io, 'delete'):
                self._remote_io.delete()
