import * as d3 from 'd3';

/**
 * Motion preference and D3 transition timing helpers
 * (see docs/adr/0001-interactive-viz-calm-light-deviations.md).
 */

export const REDUCED_MOTION_QUERY = '(prefers-reduced-motion: reduce)';

export interface TransitionTimingOptions {
    /** Suppresses motion on initial mount so first paint renders synchronously at 0 ms. */
    isInitialPaint?: boolean;
    /** Override for testing; defaults to the live `prefers-reduced-motion: reduce` media query. */
    reducedMotion?: boolean;
}

type AttrValue = string | number | boolean | null;

/** Structural subset shared by `d3.Selection` and `d3.Transition` for attribute/text updates. */
export interface AttrTarget<GElement extends d3.BaseType, Datum> {
    attr(name: string, value: AttrValue): this;
    attr(name: string, value: d3.ValueFn<GElement, Datum, AttrValue>): this;
    text(value: AttrValue): this;
    text(value: d3.ValueFn<GElement, Datum, AttrValue>): this;
    select<DescElement extends d3.BaseType>(selector: string): AttrTarget<DescElement, Datum>;
}

/** True when the user prefers reduced motion (`prefers-reduced-motion: reduce`). */
export function prefersReducedMotion(
    matchMediaFn: ((query: string) => { matches: boolean }) | undefined =
        typeof window !== 'undefined' && typeof window.matchMedia === 'function'
            ? window.matchMedia.bind(window)
            : undefined,
): boolean {
    return matchMediaFn ? matchMediaFn(REDUCED_MOTION_QUERY).matches : false;
}

/**
 * Resolve a D3 transition duration in milliseconds.
 * Returns 0 on initial paint or whenever `prefers-reduced-motion: reduce` is active.
 */
export function resolveTransitionDuration(
    ms: number,
    options: TransitionTimingOptions = {},
): number {
    if (options.isInitialPaint) return 0;
    const reduced = options.reducedMotion ?? prefersReducedMotion();
    return reduced ? 0 : Math.max(0, ms);
}

/**
 * Return a D3 transition when `duration > 0`, or interrupt any active transition and
 * return the selection directly so updates apply synchronously at 0 ms (avoiding the
 * 1-frame defer of `transition().duration(0)`).
 */
export function maybeTransition<GElement extends d3.BaseType, Datum, PElement extends d3.BaseType, PDatum>(
    selection: d3.Selection<GElement, Datum, PElement, PDatum>,
    duration: number,
): AttrTarget<GElement, Datum> {
    return duration > 0 ? selection.transition().duration(duration) : selection.interrupt();
}

/** Fade exiting SVG elements out when `duration > 0`, or remove them immediately at 0 ms. */
export function removeWithFade<GElement extends d3.BaseType, Datum, PElement extends d3.BaseType, PDatum>(
    exitSelection: d3.Selection<GElement, Datum, PElement, PDatum>,
    opacityAttr: 'opacity' | 'stroke-opacity',
    duration: number,
): void {
    if (duration === 0) {
        exitSelection.interrupt().remove();
    } else {
        exitSelection.transition().duration(duration).attr(opacityAttr, 0).remove();
    }
}

/** Apply a zoom transform smoothly under normal motion, or synchronously at 0 ms under reduced motion. */
export function applyZoomTransform(
    svg: SVGSVGElement,
    zoom: d3.ZoomBehavior<SVGSVGElement, unknown>,
    transform: d3.ZoomTransform,
    durationMs: number,
    ease?: (normalizedTime: number) => number,
): void {
    const duration = resolveTransitionDuration(durationMs);
    const selection = d3.select(svg);
    if (duration === 0) {
        selection.interrupt().call(zoom.transform, transform);
        return;
    }
    const transition = selection.transition().duration(duration);
    if (ease) transition.ease(ease);
    transition.call(zoom.transform, transform);
}
