/**
 * Shared utilities for distro visualisation components.
 * Import from here instead of duplicating in FamilyTree / RadialTree.
 * Shared UI pieces live in src/components/DistroWidgets.tsx.
 */

import type { DistroNode } from '../hooks/useDistroData';

// ─── Date helpers ─────────────────────────────────────────────────────────────

export function parseDate(d?: string | null): Date {
    if (!d) return new Date(8640000000000000);
    const parts = d.split(/[.-]/);
    const year  = parseInt(parts[0], 10);
    if (isNaN(year)) return new Date(8640000000000000);
    const month = parts[1] ? parseInt(parts[1], 10) - 1 : 0;
    const day   = parts[2] ? parseInt(parts[2], 10) : 1;
    const date  = new Date(year, isNaN(month) ? 0 : month, isNaN(day) ? 1 : day);
    return isNaN(date.getTime()) ? new Date(8640000000000000) : date;
}

export function getYear(d?: string | null): number {
    if (!d) return 9999;
    const date = parseDate(d);
    const time = date.getTime();
    if (isNaN(time) || time >= 8640000000000000) return 9999;
    const fullYear = date.getFullYear();
    if (isNaN(fullYear) || fullYear > 3000) return 9999;
    const startOfYear = new Date(fullYear, 0, 1);
    const dayOfYear   = (time - startOfYear.getTime()) / 86400000;
    return fullYear + dayOfYear / 366;
}

// ─── Logo helpers ─────────────────────────────────────────────────────────────

export type LogoStatus = 'pending' | 'loaded' | 'missing';

export interface LogoDisplay {
    showImage: boolean;
    showMedallion: boolean;
}

/** Local self-hosted logo URL. */
export function getLogoUrl(node: DistroNode): string {
    return `/logos/${node.id}.png`;
}

/**
 * Visibility of a tree node's logo image and medallion disc for a given zoom state.
 * The medallion stays hidden until the local image confirms load so distributions
 * without a local logo keep their coloured or hollow dot visible.
 */
export function getLogoDisplay(zoomedIn: boolean, status: LogoStatus): LogoDisplay {
    if (!zoomedIn || status === 'missing') {
        return { showImage: false, showMedallion: false };
    }
    return { showImage: true, showMedallion: status === 'loaded' };
}

// ─── Popularity ───────────────────────────────────────────────────────────────

/** Popularity rank number (lower = more popular). Returns 9999 when unknown. */
export function getPopularityRank(node: DistroNode): number {
    return node.popularity ? parseInt(node.popularity) : 9999;
}

/** True if this distro is in the top-50 by DistroWatch page hits. */
export function isPrimaryDistro(node: DistroNode): boolean {
    return getPopularityRank(node) <= 50;
}
