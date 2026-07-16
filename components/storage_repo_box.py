"""StorageRepoBox — generic small text-based storage-repository box.

Used in the "Protected Data Layer" row whenever a site has more than one
distinct underlying storage repository (e.g. an Azure environment where
RSV holds VM/Files/SQL-in-VM recovery points, but SQL DB/MI/Cosmos/MySQL
each keep their own PITR/LTR/Continuous storage independent of RSV).

Visually matches RSVTarget (same box language) so a row of these plus
RSVTarget reads as one family of "repository" cards — each is a stable
anchor point for a future workload -> repository line-mapping pass.
"""
from .base import Component, rect, text


class StorageRepoBox(Component):
    W, H = 1.32, 0.52

    def __init__(self, label, sublabel='', color='#0078D4', bg='#001F3D', covers=None):
        self.label = label or 'Storage'
        self.sublabel = sublabel or ''
        self.color = color
        self.bg = bg
        # 0-based workload-chip indices this repository protects — used by
        # ProtectedDataLayer to best-effort-align this box under the chip(s)
        # it covers. Purely a layout hint; doesn't affect what's drawn here.
        self.covers = covers or []

    def preferred_size(self):
        return (self.W + 0.10, self.H + 0.10)

    def render(self, x, y, w, h):
        bx = x + (w - self.W) / 2
        by = y + (h - self.H) / 2
        shapes = [
            rect(bx, by, self.W, self.H,
                 fill=self.bg, stroke=self.color, sw=1.5, radius=0.06),
            text(bx, by + 0.06, self.W, 0.24,
                 self.label, fs=8.5, color='#FFFFFF',
                 bold=True, align='center', valign='middle'),
        ]
        if self.sublabel:
            shapes.append(text(bx, by + 0.29, self.W, 0.20,
                               self.sublabel, fs=6.5, color='#8FCBFF',
                               align='center', valign='middle'))
        return shapes
