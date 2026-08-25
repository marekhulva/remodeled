"""
ADForestSite — Active Directory forest as its own first-class site box.

Mirrors SaaSSite's container language (label + underline above, bordered
container, optional callout below) so it reads as a sibling of the M365
box, not a bolted-on widget. Contents top to bottom:

  Header bar "Active Directory Forest"
  Domain-controller server icons + "N Domain Controllers"
  "State comparison" timeline — a row of AD recovery points, one marked
    the last clean state
  Footer — "Full forest recovery · RTO < 1 hr"

Wording is deliberate: ADE compares AD backups to show what CHANGED so an
admin can pinpoint the last clean state. It does not scan for malware —
never claim "detects compromised backups" here or anywhere this card's
text is edited.
"""
from .base import Component, rect, text, oval, image
from .tokens import COLORS, IMAGES
from .header_bar import HeaderBar
from .callout import Callout

_STATE_COLOR = {
    'ok':          COLORS['border_medium'],
    'clean':       COLORS['positive'],
    'compromised': COLORS['negative'],
}
_STATE_MARK = {
    'ok': '',
    'clean': '✓',
    'compromised': '✗',
}


class ADForestSite(Component):
    priority   = 2           # same weight as SaaSSite — small sibling site
    placement  = 'anchor'
    zone       = 'main_row'
    agp_source = 'explicit'  # only feeds AGP when named in source_site_ids

    LABEL_H = 0.24
    UNDERLINE_H = 0.03
    LABEL_BLOCK_H = LABEL_H + UNDERLINE_H
    LABEL_GAP = 0.06
    INNER_PAD = 0.14
    CALLOUT_GAP = 0.08
    CONTAINER_RADIUS = 0.08

    HEADER_H = 0.22
    HEADER_GAP = 0.08

    DC_ICON = 0.34
    DC_GAP = 0.06
    DC_MAX_DRAWN = 4
    DC_ROW_H = DC_ICON + 0.18   # icon + label line
    DC_LABEL_H = 0.15
    SECTION_GAP = 0.14

    TIMELINE_TITLE_H = 0.16
    TIMELINE_DOT = 0.14
    TIMELINE_H = 0.50
    TIMELINE_LABEL_H = 0.13

    FOOTER_H = 0.16

    CONTAINER_W = 2.85

    def __init__(self, name='Active Directory', domain_controllers=1,
                 rto_label='1 hr', recovery_points=None,
                 callout=None, **_extra):
        self.name = name
        self.domain_controllers = max(1, int(domain_controllers or 1))
        self.rto_label = rto_label or '1 hr'
        # Default: neutral timeline with exactly one clean point — never
        # depict an attack (all-red) unless the caller explicitly says so.
        self.recovery_points = recovery_points or [
            {'label': 'Mon', 'state': 'ok'}, {'label': 'Tue', 'state': 'ok'},
            {'label': 'Wed', 'state': 'ok'}, {'label': 'Thu', 'state': 'clean'},
            {'label': 'Fri', 'state': 'ok'}, {'label': 'Sat', 'state': 'ok'},
        ]
        self.callout = (Callout(callout['message'], callout.get('kind', 'positive'))
                        if callout else None)

    @classmethod
    def from_dict(cls, d):
        af = d.get('ad_forest') or {}
        return cls(name=d.get('name') or 'Active Directory',
                   domain_controllers=af.get('domain_controllers'),
                   rto_label=af.get('rto_label'),
                   recovery_points=af.get('recovery_points'),
                   callout=d.get('callout'))

    # ── sizing ──────────────────────────────────────────────────────────
    def _dc_drawn(self):
        return min(self.domain_controllers, self.DC_MAX_DRAWN)

    def _inner_h(self):
        return (self.HEADER_H + self.HEADER_GAP
                + self.DC_ROW_H + self.SECTION_GAP
                + self.TIMELINE_TITLE_H + self.TIMELINE_H
                + self.TIMELINE_LABEL_H + self.SECTION_GAP
                + self.FOOTER_H)

    def container_rect(self, x, y, w, h):
        callout_reserve = 0
        if self.callout is not None:
            _, cc_h = self.callout.preferred_size()
            callout_reserve = self.CALLOUT_GAP + cc_h
        cy = y + self.LABEL_BLOCK_H + self.LABEL_GAP
        ch = h - self.LABEL_BLOCK_H - self.LABEL_GAP - callout_reserve
        return (x, cy, w, ch)

    def preferred_size(self):
        w = self.CONTAINER_W + self.INNER_PAD * 2
        h = (self.LABEL_BLOCK_H + self.LABEL_GAP
             + self._inner_h() + self.INNER_PAD * 2)
        if self.callout is not None:
            _, ch = self.callout.preferred_size()
            h += self.CALLOUT_GAP + ch
        return (w, h)

    # ── render ──────────────────────────────────────────────────────────
    def render(self, x, y, w, h):
        shapes = []

        label_w = min(w * 0.85, 2.9)
        label_x = x + (w - label_w) / 2
        shapes.append(text(label_x, y, label_w, self.LABEL_H,
                           self.name, fs=12, color=COLORS['text_primary'],
                           bold=True, align='center'))
        shapes.append(rect(label_x, y + self.LABEL_H, label_w, self.UNDERLINE_H,
                           fill=COLORS['purple_primary'], stroke=None))

        callout_reserve = 0
        if self.callout is not None:
            _, cc_h = self.callout.preferred_size()
            callout_reserve = self.CALLOUT_GAP + cc_h

        min_container_h = self._inner_h() + self.INNER_PAD * 2
        given_container_h = h - self.LABEL_BLOCK_H - self.LABEL_GAP - callout_reserve
        container_h = max(given_container_h, min_container_h)
        container_top = y + self.LABEL_BLOCK_H + self.LABEL_GAP

        shapes.append(rect(x, container_top, w, container_h,
                           fill=None, stroke=COLORS['border_medium'], sw=0.75,
                           radius=self.CONTAINER_RADIUS))

        inner_x = x + self.INNER_PAD
        inner_w = w - self.INNER_PAD * 2
        cursor_y = container_top + self.INNER_PAD

        # Header bar
        shapes.extend(HeaderBar('Active Directory Forest', is_commvault=True)
                     .render(inner_x, cursor_y, inner_w, self.HEADER_H))
        cursor_y += self.HEADER_H + self.HEADER_GAP

        # Domain-controller icon row + label. Label can overflow its narrow
        # slot symmetrically (centred text) — same pattern as MediaAgent /
        # GenericServerTarget, which wrapped before this padding was added.
        drawn = self._dc_drawn()
        icons_w = drawn * self.DC_ICON + max(0, drawn - 1) * self.DC_GAP
        icons_x = inner_x + (inner_w - icons_w) / 2
        for i in range(drawn):
            if IMAGES.get('cs_server'):
                shapes.append(image(icons_x + i * (self.DC_ICON + self.DC_GAP),
                                    cursor_y, self.DC_ICON, self.DC_ICON,
                                    IMAGES['cs_server']))
        dc_label = (f'{self.domain_controllers} Domain Controller'
                   + ('' if self.domain_controllers == 1 else 's'))
        label_pad = 0.30
        shapes.append(text(inner_x - label_pad, cursor_y + self.DC_ICON + 0.02,
                           inner_w + label_pad * 2, self.DC_LABEL_H,
                           dc_label, fs=8, color=COLORS['text_muted'],
                           bold=True, align='center', valign='top'))
        cursor_y += self.DC_ROW_H + self.SECTION_GAP

        # "State comparison" timeline
        shapes.append(text(inner_x, cursor_y, inner_w, self.TIMELINE_TITLE_H,
                           'State comparison', fs=8, color=COLORS['text_muted'],
                           bold=True, align='center', valign='middle'))
        cursor_y += self.TIMELINE_TITLE_H

        points = self.recovery_points or []
        n = len(points)
        line_y = cursor_y + self.TIMELINE_H * 0.35
        if n:
            span = inner_w * 0.86
            start_x = inner_x + (inner_w - span) / 2
            step = span / max(1, n - 1) if n > 1 else 0
            shapes.append(rect(start_x, line_y - 0.006, span, 0.012,
                               fill=COLORS['border_dark'], stroke=None))
            clean_label_x = None
            for i, pt in enumerate(points):
                px = start_x + i * step if n > 1 else start_x + span / 2
                state = pt.get('state', 'ok')
                color = _STATE_COLOR.get(state, COLORS['border_medium'])
                shapes.append(oval(px - self.TIMELINE_DOT / 2, line_y - self.TIMELINE_DOT / 2,
                                   self.TIMELINE_DOT, self.TIMELINE_DOT,
                                   fill=color, stroke=COLORS['bg'], sw=1,
                                   text_content=_STATE_MARK.get(state, ''),
                                   fs=6, text_color=COLORS['text_primary']))
                if state == 'clean':
                    clean_label_x = px
            if clean_label_x is not None:
                label_w = 1.4
                shapes.append(text(clean_label_x - label_w / 2,
                                   line_y + self.TIMELINE_DOT / 2 + 0.02,
                                   label_w, self.TIMELINE_LABEL_H,
                                   'last clean state', fs=6.5,
                                   color=COLORS['positive'], bold=True,
                                   align='center', valign='top'))
        cursor_y += self.TIMELINE_H + self.TIMELINE_LABEL_H + self.SECTION_GAP

        # Footer — must contain "Full Forest Recovery" (case-insensitively)
        # so the attack-simulation's findTxt('Full Forest Recovery') anchor
        # keeps resolving.
        footer = f'Full Forest Recovery · RTO < {self.rto_label}'
        shapes.append(text(inner_x, cursor_y, inner_w, self.FOOTER_H,
                           footer, fs=8, color=COLORS['positive'], bold=True,
                           align='center', valign='middle'))

        if self.callout is not None:
            cy = container_top + container_h + self.CALLOUT_GAP
            cw, ch = self.callout.preferred_size()
            cx = x + (w - cw) / 2
            shapes.extend(self.callout.render(cx, cy, cw, ch))

        return shapes
