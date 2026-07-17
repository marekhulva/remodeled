"""ADEnterpriseCard — companion card for Commvault Active Directory
Enterprise (automated full-forest recovery).

Renders inside a site's command_center_row, alongside CommvaultCloudCard /
BackupSoftwareStack — a peer control-plane service, not a workload callout.
(Contrast with WorkloadSpotlight, which pulls a single workload OUT of a
site's chip row.)

    ┌──────────────┐
    │ AD Enterprise │
    │  [icon]    🔒 │
    │ Full-forest    │
    │ recovery       │
    │ RTO < 1 hr     │
    └──────────────┘
"""
from .base import Component, rect, text, image
from .tokens import COLORS, IMAGES
from .workload_chip import WorkloadChip


class ADEnterpriseCard(Component):
    CARD_W = 2.40
    CARD_H = 1.10
    RADIUS = 0.06
    PAD_X = 0.10
    PAD_Y = 0.06

    TITLE_H = 0.30
    ICON = 0.34
    SUBTITLE_H = 0.30
    GAP = 0.04
    LOCK_FRAC = 1.30      # lock icon size relative to main icon height

    def __init__(self,
                 title='AD Enterprise',
                 subtitle='Full-forest recovery · RTO < 1 hr',
                 icon=None):
        self.title = title
        self.subtitle = subtitle
        self._icon_src = WorkloadChip._resolve_icon('AD / Entra ID', icon)

    @classmethod
    def from_dict(cls, d):
        d = d or {}
        rto = d.get('rto_label')
        subtitle = (f'Full-forest recovery · RTO < {rto}'
                    if rto else
                    'Full-forest recovery · RTO < 1 hr')
        return cls(subtitle=subtitle)

    def preferred_size(self):
        return (self.CARD_W, self.CARD_H)

    def render(self, x, y, w, h):
        card_w = min(self.CARD_W, w)
        card_h = h
        cx, cy = x, y

        # Same purple chrome as CommvaultCloudCard — reads as one
        # "Commvault-managed" pair, not two unrelated boxes.
        shapes = [
            rect(cx, cy, card_w, card_h,
                 fill=COLORS['dark_purple'],
                 stroke=COLORS['purple_primary'], sw=1.0,
                 radius=self.RADIUS),
        ]

        inner_x = cx + self.PAD_X
        inner_w = card_w - self.PAD_X * 2
        row_y = cy + self.PAD_Y

        shapes.append(text(inner_x, row_y, inner_w, self.TITLE_H,
                           self.title, fs=10, bold=True,
                           color=COLORS['text_primary'],
                           align='center', valign='middle'))
        row_y += self.TITLE_H + self.GAP

        icon_x = cx + (card_w - self.ICON) / 2
        if self._icon_src:
            shapes.append(image(icon_x, row_y, self.ICON, self.ICON,
                                self._icon_src))
        if IMAGES.get('cs_lock'):
            lock_size = self.ICON * self.LOCK_FRAC
            lock_x = inner_x + inner_w - lock_size
            lock_y = row_y + (self.ICON - lock_size) / 2
            shapes.append(image(lock_x, lock_y, lock_size, lock_size,
                                IMAGES['cs_lock']))

        row_y += self.ICON + self.GAP

        shapes.append(text(inner_x, row_y, inner_w, self.SUBTITLE_H,
                           self.subtitle, fs=7,
                           color=COLORS['text_muted'],
                           align='center', valign='middle'))
        return shapes
