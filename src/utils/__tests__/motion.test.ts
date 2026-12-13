import { describe, expect, it, vi } from 'vitest';
import { prefersReducedMotion, REDUCED_MOTION_QUERY, resolveTransitionDuration } from '../motion';

describe('prefersReducedMotion', () => {
    it('returns true when matchMedia reports reduced motion', () => {
        const matchMedia = vi.fn(() => ({ matches: true }));
        expect(prefersReducedMotion(matchMedia)).toBe(true);
        expect(matchMedia).toHaveBeenCalledWith(REDUCED_MOTION_QUERY);
    });

    it('returns false when matchMedia reports normal motion', () => {
        expect(prefersReducedMotion(() => ({ matches: false }))).toBe(false);
    });

    it('returns false safely when matchMedia is unavailable', () => {
        expect(prefersReducedMotion(undefined)).toBe(false);
    });
});

describe('resolveTransitionDuration', () => {
    it('returns 0 on initial paint even under normal motion', () => {
        expect(resolveTransitionDuration(400, { isInitialPaint: true, reducedMotion: false })).toBe(0);
    });

    it('returns 0 when prefers-reduced-motion is active', () => {
        expect(resolveTransitionDuration(750, { reducedMotion: true })).toBe(0);
        expect(resolveTransitionDuration(600, { reducedMotion: true })).toBe(0);
        expect(resolveTransitionDuration(400, { reducedMotion: true })).toBe(0);
    });

    it('preserves user-initiated durations under normal motion', () => {
        expect(resolveTransitionDuration(400, { isInitialPaint: false, reducedMotion: false })).toBe(400);
        expect(resolveTransitionDuration(600, { reducedMotion: false })).toBe(600);
        expect(resolveTransitionDuration(750, { reducedMotion: false })).toBe(750);
    });

    it('clamps negative durations to 0', () => {
        expect(resolveTransitionDuration(-50, { reducedMotion: false })).toBe(0);
    });
});
