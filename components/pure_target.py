"""PureStorageTarget — Pure FlashArray//X appliance photo + label.

Just the FlashArray product image with a "Pure Flash Array" label right
beneath it — no backdrop card or border.
"""
from .base import Component, image, text
from .tokens import IMAGES


class PureStorageTarget(Component):
    # FlashArray//X photo is ~1.5:1 (1081x707). W is the image width; the
    # parent slot is wider, so the image keeps a margin from the container edges.
    W, H = 1.48, 0.84
    LABEL_H = 0.15
    LABEL_GAP = 0.004      # tiny gap so the label hugs the image

    PURE_ORANGE = '#FB4D24'

    def preferred_size(self):
        # extra width in the slot → space between image and the card edges
        return (self.W + 0.30, self.H + 0.12)

    def render(self, x, y, w, h):
        bx = x + (w - self.W) / 2
        by = y + (h - self.H) / 2
        img_h = self.H - self.LABEL_H - self.LABEL_GAP
        shapes = []
        if IMAGES.get('pure_storage'):
            shapes.append(image(bx, by, self.W, img_h, IMAGES['pure_storage']))
        shapes.append(text(bx, by + img_h + self.LABEL_GAP,
                           self.W, self.LABEL_H,
                           'Pure Flash Array', fs=10, color=self.PURE_ORANGE,
                           bold=True, align='center', valign='top'))
        return shapes
