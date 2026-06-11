"""
SaaSAGPCard — compact Air Gap card sized to pair with SaaSAppCard.

Uses the same cloud shape + shield + provider logo as the full AGPBlock,
but without descriptive text. render(x, y, w, h) scales all internal
dimensions proportionally to the given h.
"""
from .base import Component, rect, text, image, oval
from .tokens import COLORS, IMAGES


CLOUD_META = {
    'azure': {'logo': 'cloud_azure', 'name': 'Azure',    'color': '#0078D4'},
    'aws':   {'logo': 'cloud_aws',   'name': 'AWS',      'color': '#FF9900'},
    'gcp':   {'logo': 'cloud_gcp',   'name': 'GCP',      'color': '#4285F4'},
    'oci':   {'logo': None,          'name': 'OCI',      'color': '#F80000'},
}

# Preferred (unscaled) dimensions — render scales to given h
_SCALE = 0.72
CLOUD_W     = 1.30 * _SCALE
CLOUD_H     = 0.68 * _SCALE
SHIELD_SIZE = 0.34 * _SCALE
LOGO_SIZE   = SHIELD_SIZE * 0.65
ICON_GAP    = CLOUD_W * 0.06
ICONS_Y_CENTER = 0.55


class SaaSAGPCard(Component):
    priority   = 3          # paired with SaaSAppCard — shrinks together
    placement  = 'fill'
    zone       = 'float'
    agp_source = 'never'

    # No card box, no status bullets — just the big cloud + its inner icons,
    # with a small "Air Gap Protect" label on top (matches the main AGP cloud).
    LABEL_H       = 0.18
    UNDERLINE_H   = 0.0
    LABEL_BLOCK_H = LABEL_H + UNDERLINE_H
    LABEL_GAP     = 0.04
    # Big cloud: use the full (unscaled) cloud footprint, slot a touch wider.
    BIG_CLOUD_W   = 1.30
    BIG_CLOUD_H   = 0.68
    BIG_SHIELD    = 0.34
    BIG_LOGO      = 0.34 * 0.65
    BIG_ICON_GAP  = 1.30 * 0.06
    CARD_W        = BIG_CLOUD_W + 0.12

    def __init__(self, cloud_provider='azure', **_extra):
        self.cloud_provider = cloud_provider.lower()
        meta = CLOUD_META.get(self.cloud_provider, CLOUD_META['azure'])
        self.cloud_name  = meta['name']
        self.cloud_color = meta['color']
        self._logo_key   = meta['logo']

    @classmethod
    def from_config(cls, config):
        return cls(cloud_provider=config.get('cloud_provider', 'azure'))

    def preferred_size(self):
        h = self.LABEL_BLOCK_H + self.LABEL_GAP + self.BIG_CLOUD_H
        return (self.CARD_W, h)

    def line_anchor_y(self, y, scale=1.0):
        """Y center of the cloud icon — where connection lines terminate."""
        return (y
                + (self.LABEL_H + self.UNDERLINE_H) * scale
                + self.LABEL_GAP * scale
                + self.BIG_CLOUD_H * scale * ICONS_Y_CENTER)

    def render(self, x, y, w, h):
        pref_h = self.preferred_size()[1]
        s = h / pref_h if pref_h > 0 else 1.0

        cloud_w     = self.BIG_CLOUD_W * s
        cloud_h     = self.BIG_CLOUD_H * s
        shield_size = self.BIG_SHIELD  * s
        logo_size   = self.BIG_LOGO    * s
        icon_gap    = self.BIG_ICON_GAP * s
        label_h     = self.LABEL_H     * s
        label_gap   = self.LABEL_GAP   * s

        shapes = []

        # Label on top (no card, no bullets)
        shapes.append(text(x, y, w, label_h,
                           'Air Gap Protect', fs=max(6, round(9 * s)),
                           color=COLORS['text_primary'],
                           bold=True, align='center', valign='middle'))

        # Big cloud, centered, no surrounding card box
        cloud_x = x + (w - cloud_w) / 2
        cloud_y = y + label_h + label_gap
        shapes.append(image(cloud_x, cloud_y, cloud_w, cloud_h, IMAGES['agp_cloud']))

        # Shield + provider logo centered inside the cloud
        row_w = shield_size + icon_gap + logo_size
        row_x = cloud_x + (cloud_w - row_w) / 2
        row_cy = cloud_y + cloud_h * ICONS_Y_CENTER

        shapes.append(image(row_x, row_cy - shield_size / 2,
                            shield_size, shield_size, IMAGES['agp_shield']))
        logo_x = row_x + shield_size + icon_gap
        logo_y = row_cy - logo_size / 2
        if self._logo_key and IMAGES.get(self._logo_key):
            shapes.append(image(logo_x, logo_y, logo_size, logo_size,
                                IMAGES[self._logo_key]))
        else:
            shapes.append(oval(logo_x, logo_y, logo_size, logo_size,
                               fill=self.cloud_color,
                               stroke=COLORS['border_medium'], sw=0.75,
                               text_content=self.cloud_name,
                               fs=max(5, round(7 * s)), text_color='#FFFFFF'))

        return shapes
