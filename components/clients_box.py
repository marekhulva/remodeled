"""
ClientsAndStorage — bounded sub-zone.

Visual:
    ┌─ sub-zone box (rounded, dark fill, subtle border) ─┐
    │   [ Clients & Protected Storage ] ← header bar    │
    │                                                    │
    │   [logo][logo]   ← platform logos (icon only)     │
    │   * assumed                                        │
    │   [icon][icon][icon][icon][icon]  ← chips row      │
    │                                                    │
    │              100 VMs | 10TB       ← summary        │
    └────────────────────────────────────────────────────┘
"""
import os as _os
import io as _io
from PIL import Image as _PIL

from .base import Component, rect, text, image
from .tokens import COLORS, SPACE
from .header_bar import HeaderBar
from .workload_chip import WorkloadChip

_ASSETS_ROOT = _os.path.normpath(
    _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', 'assets')
)


def _logo_aspect(icon_src: str) -> float:
    """Width/height ratio of a cached logo PNG. Falls back to 1.0 on any error."""
    if not icon_src:
        return 1.0
    try:
        img = _PIL.open(_os.path.join(_ASSETS_ROOT, icon_src))
        w, h = img.size
        return (w / h) if h > 0 else 1.0
    except Exception:
        return 1.0


class ClientsAndStorage(Component):
    BOX_RADIUS = 0.08
    BOX_PAD = 0.05
    GAP_AFTER_HEADER = 0.03
    GAP_AFTER_CHIPS = 0.02
    GAP_BETWEEN_CHIP_ROWS = 0.01
    ASSUMED_TAG_H = 0.06
    SUMMARY_H = 0.18
    CHIP_GAP = SPACE['xs']
    PLATFORM_LOGO_W = 0.90  # target width per logo — height follows natural aspect ratio
    PLATFORM_ROW_H  = 0.32  # minimum row height; thin logos are vertically centered within it
    MAX_CHIPS_PER_ROW = 4

    def __init__(self, workloads, vm_count, storage_tb, is_commvault=True,
                 unit_label='VMs', platforms=None, platforms_assumed=False,
                 max_chips_per_row=None):
        # Each workload is either a string (label) or a dict
        # {"label": ..., "icon": ...} for explicit icon override.
        self.chips = [self._make_chip(w) for w in workloads]
        # Per-card override — e.g. one consolidated Azure card that wants
        # all workload icons on a single line instead of wrapping at 4.
        self.max_chips_per_row = max_chips_per_row or self.MAX_CHIPS_PER_ROW
        # Platform/hypervisor logos (VMware, Hyper-V, Nutanix…) shown above
        # workload chips. Rendered as icon-only (no text label).
        self.platform_chips = [self._make_chip(p) for p in (platforms or [])]
        self.platform_aspects = [_logo_aspect(c._icon_src) for c in self.platform_chips]
        self.platforms_assumed = platforms_assumed
        self.vm_count = vm_count
        self.storage_tb = storage_tb
        self.is_commvault = is_commvault
        self.unit_label = unit_label   # 'VMs' on-prem, 'Instances' for cloud sites
        self.header = HeaderBar('Protected Workloads', is_commvault)

    @staticmethod
    def _make_chip(w):
        if isinstance(w, dict):
            return WorkloadChip(w['label'], icon=w.get('icon'),
                                unprotected=w.get('unprotected', False))
        return WorkloadChip(w)

    def _chip_rows(self):
        """Split chips into rows of up to max_chips_per_row."""
        return [self.chips[i:i + self.max_chips_per_row]
                for i in range(0, len(self.chips), self.max_chips_per_row)]

    def _platform_chip_rows(self):
        return [self.platform_chips[i:i + self.MAX_CHIPS_PER_ROW]
                for i in range(0, len(self.platform_chips), self.MAX_CHIPS_PER_ROW)]

    def _platform_row_sizes(self, row_chips, inner_w):
        """Returns (row_h, [(pcw, pch) per chip]).
        All logos get the same target width; pch follows natural aspect ratio.
        The whole row scales down uniformly if total width exceeds inner_w."""
        if not row_chips:
            return 0.0, []
        idxs = [self.platform_chips.index(c) for c in row_chips]
        aspects = [self.platform_aspects[i] for i in idxs]
        n = len(row_chips)
        tw = self.PLATFORM_LOGO_W
        total_w = n * tw + (n - 1) * self.CHIP_GAP
        scale = min(1.0, inner_w / total_w) if total_w > 0 else 1.0
        aw = tw * scale
        chip_sizes = [(aw, aw / a) for a in aspects]
        # Row height is at least PLATFORM_ROW_H so flat logos get breathing room
        row_h = max(self.PLATFORM_ROW_H * scale, max(h for _, h in chip_sizes))
        return row_h, chip_sizes

    def _platform_block_h(self, inner_w):
        """Total height consumed by platform logos + assumed tag."""
        if not self.platform_chips:
            return 0.0
        prows = self._platform_chip_rows()
        h = sum(self._platform_row_sizes(r, inner_w)[0] for r in prows)
        h += (len(prows) - 1) * self.GAP_BETWEEN_CHIP_ROWS
        if self.platforms_assumed:
            h += self.ASSUMED_TAG_H
        h += self.GAP_BETWEEN_CHIP_ROWS
        return h

    UNPROTECTED_LABEL_H = 0.19   # extra row height reserved when any chip is flagged

    def preferred_size(self):
        if self.chips:
            cw, chip_h = self.chips[0].preferred_size()
            rows = self._chip_rows()
            widest = max(len(r) for r in rows)
            chips_w = widest * cw + (widest - 1) * self.CHIP_GAP
            rows_with_gap = sum(self.UNPROTECTED_LABEL_H
                               for r in rows if any(c.unprotected for c in r))
            chips_h = (len(rows) * chip_h
                       + (len(rows) - 1) * self.GAP_BETWEEN_CHIP_ROWS
                       + rows_with_gap)
        else:
            chips_w, chip_h, chips_h = 0, 0, 0

        header_w, header_h = self.header.preferred_size()
        # Width driven by workload chips + header; platform logos always fit within it
        w = max(chips_w + self.BOX_PAD * 2 + 0.04, header_w)
        inner_w_est = w - self.BOX_PAD * 2
        platform_block_h = self._platform_block_h(inner_w_est)
        h = (header_h + self.GAP_AFTER_HEADER
             + platform_block_h
             + chips_h + self.GAP_AFTER_CHIPS
             + self.SUMMARY_H + self.BOX_PAD)
        return (w, h)

    def render(self, x, y, w, h):
        shapes = [
            # Sub-zone bounded box
            rect(x, y, w, h,
                 fill=COLORS['subzone_bg'],
                 stroke=COLORS['border_dark'], sw=0.5,
                 radius=self.BOX_RADIUS),
        ]

        inner_x = x + self.BOX_PAD
        inner_w = w - self.BOX_PAD * 2

        # Header bar — FLUSH with sub-zone top/left/right (no inset)
        header_h = self.header.preferred_size()[1]
        shapes.extend(self.header.render(x, y, w, header_h))
        cy = y + header_h + self.GAP_AFTER_HEADER

        # Platform logos — fixed width per logo, height from natural aspect ratio.
        if self.platform_chips:
            prows = self._platform_chip_rows()
            for row_i, row_chips in enumerate(prows):
                row_h, chip_sizes = self._platform_row_sizes(row_chips, inner_w)
                row_w = sum(pcw for pcw, _ in chip_sizes) + (len(row_chips) - 1) * self.CHIP_GAP
                chip_x = inner_x + (inner_w - row_w) / 2
                for chip, (pcw, pch) in zip(row_chips, chip_sizes):
                    cy_chip = cy + (row_h - pch) / 2  # vertically center in row
                    if chip._icon_src:
                        shapes.append(image(chip_x, cy_chip, pcw, pch, chip._icon_src))
                    else:
                        shapes.append(text(chip_x, cy_chip + pch * 0.3, pcw, pch * 0.4,
                                           chip.label, fs=8,
                                           color=COLORS['text_muted'], align='center'))
                    chip_x += pcw + self.CHIP_GAP
                cy += row_h
                if row_i < len(prows) - 1:
                    cy += self.GAP_BETWEEN_CHIP_ROWS

            # "* assumed" tag directly below logos when value is unconfirmed
            if self.platforms_assumed:
                shapes.append(text(inner_x, cy, inner_w, self.ASSUMED_TAG_H,
                                   '* assumed', fs=7,
                                   color=COLORS.get('text_muted', '#888'),
                                   align='center'))
                cy += self.ASSUMED_TAG_H

            cy += self.GAP_BETWEEN_CHIP_ROWS

        # Chips, wrapped into rows of <= MAX_CHIPS_PER_ROW. Each row is
        # centered horizontally inside the sub-zone. Scale chips down
        # proportionally if the widest row overflows the available width.
        if self.chips:
            cw, ch = self.chips[0].preferred_size()
            chip_gap = self.CHIP_GAP
            rows = self._chip_rows()
            widest = max(len(r) for r in rows)
            max_row_w = widest * cw + (widest - 1) * chip_gap
            if max_row_w > inner_w + 1e-6 and max_row_w > 0:
                scale = inner_w / max_row_w
                cw = cw * scale
                ch = ch * scale
                chip_gap = chip_gap * scale
            for row_i, row_chips in enumerate(rows):
                row_w = len(row_chips) * cw + (len(row_chips) - 1) * chip_gap
                chip_x = inner_x + (inner_w - row_w) / 2
                chip_lefts = []
                for chip in row_chips:
                    shapes.extend(chip.render(chip_x, cy, cw, ch))
                    chip_lefts.append(chip_x)
                    chip_x += cw + chip_gap

                # Group consecutive unprotected chips into ONE wider callout
                # each, instead of one cramped label per chip — e.g. Blob +
                # AD/Entra ID sitting next to each other share a single
                # "Not Immutable" spanning both, with real room for the text.
                i = 0
                while i < len(row_chips):
                    if not row_chips[i].unprotected:
                        i += 1
                        continue
                    j = i
                    while j + 1 < len(row_chips) and row_chips[j + 1].unprotected:
                        j += 1
                    span_left = chip_lefts[i]
                    span_w = (chip_lefts[j] + cw) - span_left
                    # Fixed scale=1.0 — matches the "Not Immutable" callout
                    # rendered below the container (site.py's _gap_immut) so
                    # every instance of this label reads at the same size.
                    gap_w, gap_h = 2.2, 0.24
                    gap_x = span_left + (span_w - gap_w) / 2
                    gap_y = cy + ch + 0.01
                    # Single center-aligned string (not Callout's left-aligned
                    # mark+message pair) so it centers over the chip span
                    # instead of clustering left inside the wider box.
                    shapes.append(text(gap_x, gap_y, gap_w, gap_h,
                                       '✗ Not Protected', fs=9,
                                       color=COLORS['negative'], bold=True,
                                       align='center'))
                    i = j + 1

                cy += ch
                if any(c.unprotected for c in row_chips):
                    cy += self.UNPROTECTED_LABEL_H
                if row_i < len(rows) - 1:
                    cy += self.GAP_BETWEEN_CHIP_ROWS
            cy += self.GAP_AFTER_CHIPS

        # Summary line
        shapes.append(text(inner_x, cy, inner_w, self.SUMMARY_H,
                           f'{self.vm_count} {self.unit_label} | {self.storage_tb}TB',
                           fs=10, color=COLORS['text_primary'], align='center'))
        return shapes
