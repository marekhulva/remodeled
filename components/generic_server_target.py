"""GenericServerTarget — unbranded backup target ("just servers").

Used when the SE knows backups land on servers/disk but there's no
specific appliance vendor to show (or the brand is unknown). Renders the
generic server icon with a plain label instead of falling through to the
HSX table, which would wrongly imply Commvault HyperScale X hardware.
"""
from .base import Component, image, text
from .tokens import COLORS, IMAGES


class GenericServerTarget(Component):
    W, H = 1.10, 0.84
    LABEL_H = 0.15
    LABEL_GAP = 0.004

    def __init__(self, label='Backup Servers', **_kwargs):
        self.label = label

    def preferred_size(self):
        return (self.W + 0.30, self.H + 0.12)

    def render(self, x, y, w, h):
        bx = x + (w - self.W) / 2
        by = y + (h - self.H) / 2
        img_h = self.H - self.LABEL_H - self.LABEL_GAP
        shapes = []
        if IMAGES.get('generic_server'):
            shapes.append(image(bx, by, self.W, img_h, IMAGES['generic_server']))
        # Same overflow allowance as MediaAgent — "Backup Servers" is wider
        # than the 1.1in icon and was wrapping onto the retention line.
        label_pad = 0.30
        shapes.append(text(bx - label_pad, by + img_h + self.LABEL_GAP,
                           self.W + label_pad * 2, self.LABEL_H,
                           self.label, fs=10, color=COLORS['text_muted'],
                           bold=True, align='center', valign='top'))
        return shapes
