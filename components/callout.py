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

    # Approx advance width per character at fs=9 bold, in inches. Used to
    # size the box to its text — a fixed 2.2" width was fine for short
    # messages like "Immutable" but wrapped longer ones such as
    # "Auto Recovery · 15-min RPO" onto a second line.
    CHAR_W = 0.085
    MIN_W = 2.2

    def preferred_size(self):
        text_w = 0.20 + 0.02 + len(self.message) * self.CHAR_W
        return (max(self.MIN_W, text_w) * self.scale, self.H * self.scale)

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
