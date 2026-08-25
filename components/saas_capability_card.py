"""SaaSCapabilityCard — green check-list of Commvault SaaS selling points.

Shown alongside the Unity header card whenever the scenario is selling
Commvault SaaS (any site with deployment='saas'), so the SE doesn't have
to say the "why SaaS" points out loud on every slide.

Bullets are data-driven — a scenario can override them via
`saas_capabilities: [...]`. They must stay claim-accurate for the specific
deal: the default list deliberately does NOT assert immutability, because
a DR-replication design (live replicated VMs) has no immutable copy, and
claiming otherwise in front of a customer is a credibility risk.
"""
from .base import Component, rect, text
from .tokens import COLORS

# Keep each line short enough to render on ONE row at fs=8 in a W-wide
# card — a wrapped bullet overlaps the row beneath it.
DEFAULT_SAAS_CAPABILITIES = [
    'No backup infra to build or patch',
    'Air-gapped from network & identity',
    'Upgrades & scaling fully managed',
    'SOC 2 · ISO 27001 · HIPAA · GDPR',
]


class SaaSCapabilityCard(Component):
    priority = 6            # low — first to drop if the canvas is crowded
    placement = 'header'
    W = 2.62
    PAD = 0.10
    TITLE_H = 0.17
    ROW_H = 0.155
    ROW_GAP = 0.015
    RADIUS = 0.06
    CHECK_W = 0.14

    GREEN = '#5BD99F'

    def __init__(self, capabilities=None, title='Commvault SaaS'):
        self.capabilities = [c for c in (capabilities or DEFAULT_SAAS_CAPABILITIES) if c]
        self.title = title

    def _height(self):
        rows = len(self.capabilities)
        return (self.PAD * 2 + self.TITLE_H
                + rows * self.ROW_H + max(0, rows - 1) * self.ROW_GAP)

    def preferred_size(self):
        return (self.W, self._height())

    def render(self, x, y, w, h):
        shapes = [
            rect(x, y, self.W, self._height(),
                 fill=COLORS['subzone_bg'],
                 stroke=COLORS['border_dark'], sw=0.75,
                 radius=self.RADIUS),
            text(x + self.PAD, y + self.PAD, self.W - self.PAD * 2, self.TITLE_H,
                 self.title, fs=9.5, color=COLORS['text_primary'],
                 bold=True, align='left', valign='middle'),
        ]
        row_y = y + self.PAD + self.TITLE_H
        for cap in self.capabilities:
            shapes.append(text(x + self.PAD, row_y, self.CHECK_W, self.ROW_H,
                               '✓', fs=8.5, color=self.GREEN,
                               bold=True, align='left', valign='middle'))
            shapes.append(text(x + self.PAD + self.CHECK_W, row_y,
                               self.W - self.PAD * 2 - self.CHECK_W, self.ROW_H,
                               cap, fs=8, color=COLORS['text_muted'],
                               align='left', valign='middle'))
            row_y += self.ROW_H + self.ROW_GAP
        return shapes
