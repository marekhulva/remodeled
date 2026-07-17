"""WorkloadSpotlight — highlighted single-workload panel inside a site card.

Pulls one workload OUT of the generic chip row and gives it its own
full-width showcase strip — used when a specific workload IS the story
(e.g. Azure Blob newly protected by Commvault with immutability, where
before it only had soft delete).

Visual (full inner width of the site container):

    ┌──────────────────────────────────────────────────────────┐
    │ [icon] Blob Storage    ✓ Protected by Commvault ·   🔒  │
    │        364.2 TB           Immutable                      │
    └──────────────────────────────────────────────────────────┘

Purple chrome (same as CommvaultCloudCard) + green check message — the
counterpart to the red "✗ Not Protected" flag the same workload carries
in the current-state diagram.
"""
from .base import Component, rect, text, image
from .tokens import COLORS, IMAGES
from .workload_chip import WorkloadChip


class WorkloadSpotlight(Component):
    H = 0.60
    PAD = 0.10
    ICON = 0.36
    LOCK = 0.30
    NAME_W = 1.40

    def __init__(self, label, capacity_tb=None,
                 message='Protected by Commvault · Immutable', icon=None):
        self.label = label
        self.capacity_tb = capacity_tb
        self.message = message
        # Same resolution chain as the workload chips (registry + legacy
        # CHIP_ICON aliases), so any chip-able workload gets its icon here too.
        self._icon_src = WorkloadChip._resolve_icon(label, icon)

    @classmethod
    def from_dict(cls, d):
        return cls(label=d.get('label', 'Workload'),
                   capacity_tb=d.get('capacity_tb'),
                   message=d.get('message',
                                 'Protected by Commvault · Immutable'),
                   icon=d.get('icon'))

    def preferred_size(self):
        return (3.0, self.H)

    def render(self, x, y, w, h):
        # Same chrome as CommvaultCloudCard — deep purple fill + brighter
        # purple border — so the pair reads as one "Commvault-managed" stack.
        shapes = [rect(x, y, w, h,
                       fill=COLORS['dark_purple'],
                       stroke=COLORS['purple_primary'], sw=1.0,
                       radius=0.08)]

        cx = x + self.PAD
        if self._icon_src:
            iy = y + (h - self.ICON) / 2
            shapes.append(image(cx, iy, self.ICON, self.ICON,
                                self._icon_src))
            cx += self.ICON + 0.10

        # Name + capacity stacked on the left
        title_h, cap_h = 0.20, 0.16
        ty = y + (h - (title_h + cap_h)) / 2
        shapes.append(text(cx, ty, self.NAME_W, title_h,
                           self.label, fs=10, bold=True,
                           color=COLORS['text_primary'],
                           align='left', valign='middle'))
        if self.capacity_tb:
            shapes.append(text(cx, ty + title_h, self.NAME_W, cap_h,
                               f'{self.capacity_tb} TB', fs=8,
                               color=COLORS['text_muted'],
                               align='left', valign='middle'))

        # Lock pinned to the right edge
        lock_x = x + w - self.PAD - self.LOCK
        if IMAGES.get('cs_lock'):
            shapes.append(image(lock_x, y + (h - self.LOCK) / 2,
                                self.LOCK, self.LOCK, IMAGES['cs_lock']))

        # Green status message centered in the remaining middle space
        msg_x = cx + self.NAME_W + 0.06
        msg_w = max(lock_x - 0.06 - msg_x, 0)
        shapes.append(text(msg_x, y, msg_w, h,
                           '✓  ' + self.message, fs=9, bold=True,
                           color=COLORS['positive'],
                           align='center', valign='middle'))
        return shapes
