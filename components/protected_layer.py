"""
ProtectedDataLayer — bounded sub-zone.

Visual:
    ┌─ sub-zone box (rounded, dark fill, subtle border) ─┐
    │   [ Protected Data Layer ] ← header bar           │
    │                                                    │
    │      [HSX grid or Pure logo]  ← target (centered)  │
    │      3-Node HSX | 150TB Usable (only for HSX)      │
    │                                                    │
    │        [✓ Immutable]                               │
    │        [✓ Deduped]     ← status chips (centered)   │
    │        [✓ Encrypted]                               │
    └────────────────────────────────────────────────────┘
"""
from .base import Component, rect, text
from .tokens import COLORS
from .header_bar import HeaderBar
from .hsx_table import HSXTable
from .pure_target import PureStorageTarget
from .generic_server_target import GenericServerTarget
from .vxrail_target import VxRailTarget
from .netapp_target import NetAppTarget
from .data_domain_target import DataDomainTarget
from .rsv_target import RSVTarget
from .cluster_appliance import ClusterAppliance, is_hyperconverged
from .status_label import ProtectionStatus
from .storage_repo_box import StorageRepoBox
from .workload_chip import WorkloadChip
from .tokens import SPACE


def make_target(kind, **kwargs):
    if kind == 'pure':
        return PureStorageTarget()
    if kind in ('vxrail', 'vxrail_cluster', 'production_storage'):
        # Primary backup stored on the SAME VxRail cluster that runs
        # production — the backup repo IS the production hardware.
        return VxRailTarget()
    if kind == 'netapp':
        return NetAppTarget()
    if kind in ('data_domain', 'datadomain', 'dd'):
        # Dell EMC PowerProtect Data Domain — typical NetWorker / Avamar
        # dedup backend (via DD Boost). Accept a few aliases for parser
        # ergonomics.
        return DataDomainTarget()
    if kind in ('azure_blob', 'azure_storage', 'blob'):
        # Azure Blob as a pure backup TARGET (e.g. MABS / Azure Backup Server
        # ships an offsite copy here). Not a workload — the storage box itself.
        # Reuses StorageRepoBox so its #001F3D fill matches the rest of the
        # data layer (and stays detectable by the attack-sim storage sweep).
        return StorageRepoBox(label='Blob Storage',
                              sublabel=kwargs.get('sublabel') or 'LRS · soft-delete only',
                              color='#0078D4',
                              covers=kwargs.get('covers'))
    if kind in ('rsv', 'azure_rsv', 'recovery_services_vault'):
        # Azure Recovery Services Vault — the STORAGE layer for Azure-native
        # backups (VM/Files/SQL-in-VM). Distinct from the Azure Backup
        # control-plane card (BackupSoftwareStack) that sits above it.
        return RSVTarget(redundancy=kwargs.get('redundancy', 'RA-GRS / GRS'),
                        covers=kwargs.get('covers'))
    if kind in ('server', 'servers', 'generic', 'generic_server', 'disk',
                'unknown', 'none'):
        # Backups land on plain servers/disk with no specific appliance
        # vendor (or the brand is unknown). MUST be handled explicitly —
        # the fallback at the bottom of this function returns HSXTable,
        # which would wrongly imply Commvault HyperScale X hardware.
        return GenericServerTarget()
    if is_hyperconverged(kind):
        # Rubrik / Cohesity / Unitrends — the cluster IS the controller +
        # data movers + storage. Entire site in-container layout collapses
        # to "container with the cluster appliance inside." The deployment
        # kwarg (saas|software) toggles a "Managed via <SaaS portal>"
        # subtitle for cloud-managed control planes (RSC / Helios /
        # Unitrends Cloud DRaaS).
        return ClusterAppliance(vendor=kind,
                                nodes=kwargs.get('nodes'),
                                total_tb=kwargs.get('total_tb', 90),
                                deployment=kwargs.get('deployment', 'software'))
    return HSXTable(nodes=kwargs.get('nodes', 3),
                    total_tb=kwargs.get('total_tb', 150))


class ProtectedDataLayer(Component):
    BOX_RADIUS = 0.08
    BOX_PAD = 0.05
    GAP_AFTER_HEADER = 0.04
    GAP_AFTER_TARGET = 0.04
    RETENTION_H = 0.13
    RETENTION_GAP = 0.02
    REPO_ROW_GAP = 0.10   # gap between the primary target and each secondary repo box

    def __init__(self, target_kind='hsx', is_commvault=True,
                 hsx_nodes=3, hsx_tb=150, retention_days=None,
                 deployment='software', show_status=None,
                 secondary_targets=None, primary_target_covers=None,
                 workload_count=0):
        self.header = HeaderBar('Protected Data Layer', is_commvault)
        self.target = make_target(target_kind, nodes=hsx_nodes,
                                  total_tb=hsx_tb,
                                  deployment=deployment,
                                  covers=primary_target_covers)
        # Extra storage repositories beyond the primary target — e.g. an
        # Azure environment where RSV (primary) covers VM/Files/SQL-in-VM,
        # but SQL DB/MI/Cosmos/MySQL each keep their own separate storage.
        # Rendered as a row of boxes to the right of the primary target —
        # positioned so a future workload -> repository line-mapping pass
        # has one stable anchor point per repository.
        self.secondary = [StorageRepoBox(**s) for s in (secondary_targets or [])]
        # Workload count above — needed to replicate the exact chip-column
        # geometry ClientsAndStorage uses, so this row can best-effort
        # align each box under the workload chip(s) it covers.
        self.workload_count = workload_count
        self.retention_days = retention_days
        # Small "✗ Not Immutable" under EACH box, not just once below the
        # whole container — only when there's more than one repository to
        # distinguish (a single-target on-prem site keeps the existing
        # container-level callout; that's plenty for one box).
        self.show_per_box_gap = (not is_commvault) and bool(self.secondary)
        self.GAP_LABEL_H = 0.28 if self.show_per_box_gap else 0.0
        # RULE: the (Immutable / Deduped / Encrypted) status chips only
        # render on HSX storage layers and on the AGP card. Pure, NetApp,
        # Data Domain, and hyperconverged appliances suppress them.
        # An explicit `show_status` kwarg overrides the default — pass
        # True/False from the scenario to flip on a case-by-case basis.
        if show_status is None:
            show_status = (target_kind == 'hsx')
        self.show_status = bool(show_status)
        self.status = ProtectionStatus() if self.show_status else None

    def _row_sizes(self):
        """Sizes of [primary target, *secondary boxes] in row order."""
        return [self.target.preferred_size()] + [s.preferred_size() for s in self.secondary]

    def preferred_size(self):
        header_w, header_h = self.header.preferred_size()
        sizes = self._row_sizes()
        row_w = sum(sz[0] for sz in sizes) + self.REPO_ROW_GAP * (len(sizes) - 1)
        row_h = max(sz[1] for sz in sizes)
        status_w, status_h = (self.status.preferred_size()
                              if self.status else (0, 0))
        w = max(header_w, row_w + self.BOX_PAD * 2, status_w + self.BOX_PAD * 2)
        retention_block = (self.RETENTION_GAP + self.RETENTION_H
                           if self.retention_days else 0)
        status_block = (self.GAP_AFTER_TARGET + status_h) if self.status else 0
        h = (header_h + self.GAP_AFTER_HEADER
             + row_h + self.GAP_LABEL_H + retention_block
             + status_block
             + self.BOX_PAD)
        return (w, h)

    def render(self, x, y, w, h):
        shapes = [
            rect(x, y, w, h,
                 fill=COLORS['subzone_bg'],
                 stroke=COLORS['border_dark'], sw=0.5,
                 radius=self.BOX_RADIUS),
        ]

        inner_x = x + self.BOX_PAD
        inner_w = w - self.BOX_PAD * 2

        # Header FLUSH with sub-zone top/left/right
        header_h = self.header.preferred_size()[1]
        shapes.extend(self.header.render(x, y, w, header_h))
        cy = y + header_h + self.GAP_AFTER_HEADER

        # Target row: primary target (e.g. RSV) first, any secondary
        # storage repositories to its right, in that order.
        items = [self.target] + self.secondary
        sizes = self._row_sizes()
        th = max(sz[1] for sz in sizes)

        if self.workload_count and any(getattr(it, 'covers', None) for it in items):
            # Best-effort column alignment: each box is pulled toward the
            # horizontal center of the workload chip(s) it covers, but
            # never allowed to overlap its neighbor — a single-workload
            # repository box (~1.3") is wider than one chip column (~0.73"),
            # so exact per-column alignment isn't physically possible once
            # labels need to stay readable. This replicates the SAME chip
            # centering math ClientsAndStorage uses (same inner_w, same
            # BOX_PAD) so column i lines up with chip i as closely as the
            # box widths allow. NOTE: duplicated math, not shared code —
            # if ClientsAndStorage's chip layout formula changes, this
            # needs to change with it (see ROADMAP_JULY.md).
            chip_w, _ = WorkloadChip.W, WorkloadChip.H
            chip_gap = SPACE['xs']
            n = self.workload_count
            chip_row_w = n * chip_w + (n - 1) * chip_gap
            if chip_row_w > inner_w and chip_row_w > 0:
                scale = inner_w / chip_row_w
                chip_w *= scale
                chip_gap *= scale
                chip_row_w = inner_w
            chip_start_x = inner_x + (inner_w - chip_row_w) / 2

            def ideal_center(covers):
                if not covers:
                    return None
                lo, hi = min(covers), max(covers)
                left = chip_start_x + lo * (chip_w + chip_gap)
                right = chip_start_x + hi * (chip_w + chip_gap) + chip_w
                return (left + right) / 2

            # Check whether column-aligned placement is geometrically
            # possible BEFORE committing to it: if any box is wider than
            # the column(s) it covers, snapping it to that column's ideal
            # center pushes every box after it further right, one collision
            # compounding into the next — by the last box it can drift past
            # columns that have nothing to do with it (worse than useless,
            # it reads as a wrong mapping) and re-stretch the container.
            # Detect that up front and fall back to simple grouped centering
            # rather than ship visible drift.
            ideal_left = []
            for it, sz in zip(items, sizes):
                c = ideal_center(getattr(it, 'covers', None))
                ideal_left.append(inner_x if c is None else c - sz[0] / 2)
            fits = all(
                ideal_left[i + 1] >= ideal_left[i] + sizes[i][0] + self.REPO_ROW_GAP
                for i in range(len(items) - 1)
            )

            if fits:
                placements = []
                rx_cursor = None
                for it, sz, bx in zip(items, sizes, ideal_left):
                    if rx_cursor is not None:
                        bx = max(bx, rx_cursor + self.REPO_ROW_GAP)
                    placements.append((it, bx, sz))
                    rx_cursor = bx + sz[0]
            else:
                row_w = sum(sz[0] for sz in sizes) + self.REPO_ROW_GAP * (len(sizes) - 1)
                rx = inner_x + (inner_w - row_w) / 2
                placements = []
                for it, sz in zip(items, sizes):
                    placements.append((it, rx, sz))
                    rx += sz[0] + self.REPO_ROW_GAP
        else:
            # No alignment hints — center the whole row as a group (the
            # original behavior; also what every non-Azure site still uses).
            row_w = sum(sz[0] for sz in sizes) + self.REPO_ROW_GAP * (len(sizes) - 1)
            rx = inner_x + (inner_w - row_w) / 2
            placements = []
            for it, sz in zip(items, sizes):
                placements.append((it, rx, sz))
                rx += sz[0] + self.REPO_ROW_GAP

        for it, bx, sz in placements:
            shapes.extend(it.render(bx, cy, sz[0], sz[1]))
            if self.show_per_box_gap:
                # Fixed scale=1.0 — matches the "Not Immutable" callout
                # rendered below the container (site.py's _gap_immut) so
                # every instance of this label reads at the same size.
                gap_w, gap_h = 2.2, 0.24
                gap_x = bx + (sz[0] - gap_w) / 2
                # Box's own preferred_size() pads +0.05" on every side beyond
                # its visible border, so the true visible bottom is
                # `sz[1] - 0.05`, not `sz[1]`. Sit tight against that instead
                # of the padded box height.
                gap_y = cy + sz[1] - 0.03
                # Callout's own mark+message are two left-aligned text boxes,
                # so inside a 2.2"-wide region they cluster left instead of
                # centering over a card this narrow (~1.3-1.6"). Draw as one
                # center-aligned string instead so it sits centered.
                shapes.append(text(gap_x, gap_y, gap_w, gap_h,
                                   '✗ Not Immutable', fs=9,
                                   color=COLORS['negative'], bold=True,
                                   align='center'))
        cy += th + self.GAP_LABEL_H

        # Optional retention line under the target's capacity label
        if self.retention_days:
            cy += self.RETENTION_GAP
            shapes.append(text(inner_x, cy, inner_w, self.RETENTION_H,
                               f'{self.retention_days}-day retention',
                               fs=8, bold=True,
                               color=COLORS['positive'],
                               align='center', valign='middle'))
            cy += self.RETENTION_H

        # Status chips — only on HSX (and on AGP, which renders its own
        # status independently). Skip entirely when self.status is None
        # so no vertical space is reserved.
        if self.status is not None:
            cy += self.GAP_AFTER_TARGET
            sw, sh = self.status.preferred_size()
            sx = inner_x + (inner_w - sw) / 2
            shapes.extend(self.status.render(sx, cy, sw, sh))
        return shapes
