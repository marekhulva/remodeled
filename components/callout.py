"""Callout — compact green/red status line with leading check/X."""
from .base import Component, text
from .tokens import COLORS


class Callout(Component):
    H = 0.24

    def __init__(self, message, kind='positive', scale=1.0):
        self.message = message
        self.kind = kind
        # Lets the same component drop into tight spots (under a single
        # workload chip, under a storage-repo box) without a separate
        # mini-callout class — everything scales together.
        self.scale = scale

    def preferred_size(self):
        return (2.2 * self.scale, self.H * self.scale)

    def render(self, x, y, w, h):
        if self.kind == 'positive':
            mark, color = '✓', COLORS['positive']
        else:
            mark, color = '✗', COLORS['negative']
        s = self.scale
        line_h = 0.16 * s
        mark_w = 0.20 * s
        gap = 0.02 * s
        ty = y + (h - line_h) / 2
        return [
            text(x, ty, mark_w, line_h,
                 mark, fs=10 * s, color=color, bold=True),
            text(x + mark_w + gap, ty, max(w - mark_w - gap, 0), line_h,
                 self.message, fs=9 * s, color=color, bold=True),
        ]
