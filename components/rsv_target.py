"""RSVTarget — text-based Azure Recovery Services Vault storage label.

Represents the STORAGE layer for Azure-native backups (distinct from the
Azure Backup control-plane card rendered by BackupSoftwareStack). RSV is
where the recovery points actually live — the repository, not the software.
"""
from .base import Component, rect, text
from .tokens import COLORS


class RSVTarget(Component):
    W, H = 1.55, 0.52

    def __init__(self, redundancy='RA-GRS / GRS', covers=None):
        self.redundancy = redundancy or 'RA-GRS / GRS'
        # See StorageRepoBox.covers — same layout-alignment hint.
        self.covers = covers or []

    def preferred_size(self):
        return (self.W + 0.10, self.H + 0.10)

    def render(self, x, y, w, h):
        bx = x + (w - self.W) / 2
        by = y + (h - self.H) / 2
        return [
            rect(bx, by, self.W, self.H,
                 fill='#001F3D', stroke='#0078D4', sw=1.5, radius=0.06),
            text(bx, by + 0.06, self.W, 0.24,
                 'Recovery Services Vault', fs=8.5, color='#FFFFFF',
                 bold=True, align='center', valign='middle'),
            text(bx, by + 0.29, self.W, 0.20,
                 self.redundancy, fs=6.5, color='#8FCBFF',
                 align='center', valign='middle'),
        ]
