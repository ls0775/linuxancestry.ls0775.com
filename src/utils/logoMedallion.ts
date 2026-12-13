import * as d3 from 'd3';
import type { DistroNode } from '../hooks/useDistroData';
import { getLogoDisplay, getLogoUrl, type LogoStatus } from './distroUtils';

export interface LogoMedallionSpec {
    tileSize: number;
    imageSize: number;
    strokeWidth: number;
    clipPathId: string;
    fill: string;
    stroke: string;
}

export interface LogoMedallionController {
    append<Datum extends { data: DistroNode }, PElement extends d3.BaseType>(
        selection: d3.Selection<SVGGElement, Datum, PElement, unknown>,
        spec: LogoMedallionSpec,
    ): void;
    syncAll(
        gNode: d3.Selection<SVGGElement, unknown, null, undefined>,
        zoomedIn: boolean,
    ): void;
}

/**
 * Tracks per-distribution local logo load/error status and keeps each tree node's
 * medallion disc hidden unless its local PNG actually loads.
 */
export function createLogoMedallionController(): LogoMedallionController {
    const statusById = new Map<string, LogoStatus>();
    let zoomedIn = false;

    const syncGroup = (group: SVGGElement, id: string) => {
        const status = statusById.get(id) ?? 'pending';
        const { showImage, showMedallion } = getLogoDisplay(zoomedIn, status);
        const logo = group.querySelector<SVGElement>('.node-logo');
        const bg = group.querySelector<SVGElement>('.node-logo-bg');
        const nextLogo = showImage ? '' : 'none';
        const nextBg = showMedallion ? '' : 'none';
        if (logo && logo.style.display !== nextLogo) logo.style.display = nextLogo;
        if (bg && bg.style.display !== nextBg) bg.style.display = nextBg;
    };

    return {
        append(selection, spec) {
            selection.append('circle')
                .attr('class', 'node-logo-bg')
                .attr('r', spec.tileSize / 2)
                .attr('fill', spec.fill)
                .attr('stroke', spec.stroke)
                .attr('stroke-width', spec.strokeWidth)
                .style('display', 'none')
                .style('pointer-events', 'none');

            // Register load/error before setting href so cached/eager responses are never missed.
            selection.append('image')
                .attr('class', 'node-logo')
                .attr('x', -spec.imageSize / 2)
                .attr('y', -spec.imageSize / 2)
                .attr('width', spec.imageSize)
                .attr('height', spec.imageSize)
                .attr('preserveAspectRatio', 'xMidYMid meet')
                .attr('clip-path', `url(#${spec.clipPathId})`)
                .style('display', 'none')
                .style('pointer-events', 'none')
                .on('load', function (_event, d) {
                    statusById.set(d.data.id, 'loaded');
                    const group = this.closest<SVGGElement>('g.node-group');
                    if (group) syncGroup(group, d.data.id);
                })
                .on('error', function (_event, d) {
                    statusById.set(d.data.id, 'missing');
                    const group = this.closest<SVGGElement>('g.node-group');
                    if (group) syncGroup(group, d.data.id);
                })
                .attr('href', d => (statusById.get(d.data.id) === 'missing' ? null : getLogoUrl(d.data)));
        },

        syncAll(gNode, nextZoomedIn) {
            zoomedIn = nextZoomedIn;
            gNode.selectAll<SVGGElement, { data: DistroNode }>('g.node-group').each(function (d) {
                syncGroup(this, d.data.id);
            });
        },
    };
}
