"""VxRailTarget — Dell EMC VxRail cluster photo + label.

Used when the customer's PRIMARY backup lands on the SAME VxRail cluster
that runs production (backup_target='vxrail'). The photo is the three
production nodes themselves — the point being made visually is that the
backup repository IS the production hardware. The label carries the
vulnerability so it reads even at a glance.
"""
from .base import Component, image, text
from .tokens import IMAGES, COLORS


class VxRailTarget(Component):
    # cropped photo is ~1.77:1 (614x346); W is the image width.
    W, H = 1.62, 1.06
    LABEL_H = 0.15
    LABEL_GAP = 0.02

    def preferred_size(self):
        return (self.W + 0.30, self.H + 0.12)

    def render(self, x, y, w, h):
        bx = x + (w - self.W) / 2
        by = y + (h - self.H) / 2
        img_h = self.H - self.LABEL_H - self.LABEL_GAP
        shapes = []
        if IMAGES.get('vxrail_cluster'):
            shapes.append(image(bx, by, self.W, img_h, IMAGES['vxrail_cluster']))
        shapes.append(text(bx, by + img_h + self.LABEL_GAP,
                           self.W, self.LABEL_H,
                           'VxRail Cluster · Primary Backup on Production',
                           fs=8, color=COLORS['negative'],
                           bold=True, align='center', valign='top'))
        return shapes
