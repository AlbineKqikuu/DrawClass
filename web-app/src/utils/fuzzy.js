export const membership = (x, shape, bounds) => {
    if (shape === 'triangle') {
        const [a, b, c] = bounds;
        if (x <= a || x >= c) return 0.0;
        if (a < x <= b) return (x - a) / (b - a);
        return (c - x) / (c - b);
    } else if (shape === 'trapezoid') {
        const [a, b, c, d] = bounds;
        if (x <= a || x >= d) return 0.0;
        if (a < x < b) return (x - a) / (b - a);
        if (b <= x <= c) return 1.0;
        return (d - x) / (d - c);
    }
    return 0.0;
};

const INPUT_SETS = {
    HandSize: {
        Small: { shape: 'trapezoid', bounds: [0, 0, 20, 40] },
        Medium: { shape: 'triangle', bounds: [30, 50, 70] },
        Large: { shape: 'trapezoid', bounds: [60, 80, 100, 100] }
    },
    HandSpeed: {
        Slow: { shape: 'trapezoid', bounds: [0, 0, 10, 30] },
        Normal: { shape: 'triangle', bounds: [20, 50, 80] },
        Fast: { shape: 'trapezoid', bounds: [70, 90, 100, 100] }
    }
};

const OUTPUT_SETS = {
    Shumë_I_Ulet: { shape: 'trapezoid', bounds: [0, 0, 15, 25] },
    I_Ulet: { shape: 'triangle', bounds: [15, 30, 45] },
    Mesatar: { shape: 'triangle', bounds: [40, 50, 60] },
    I_Larte: { shape: 'triangle', bounds: [55, 70, 85] },
    Shumë_I_Larte: { shape: 'trapezoid', bounds: [75, 85, 100, 100] }
};

export const getFuzzyThickness = (handSize, handSpeed, method = 'mom') => {
    const sizeMu = {
        Small: membership(handSize, INPUT_SETS.HandSize.Small.shape, INPUT_SETS.HandSize.Small.bounds),
        Medium: membership(handSize, INPUT_SETS.HandSize.Medium.shape, INPUT_SETS.HandSize.Medium.bounds),
        Large: membership(handSize, INPUT_SETS.HandSize.Large.shape, INPUT_SETS.HandSize.Large.bounds),
    };

    const speedMu = {
        Slow: membership(handSpeed, INPUT_SETS.HandSpeed.Slow.shape, INPUT_SETS.HandSpeed.Slow.bounds),
        Normal: membership(handSpeed, INPUT_SETS.HandSpeed.Normal.shape, INPUT_SETS.HandSpeed.Normal.bounds),
        Fast: membership(handSpeed, INPUT_SETS.HandSpeed.Fast.shape, INPUT_SETS.HandSpeed.Fast.bounds),
    };

    const rules = [
        { set: 'Shumë_I_Larte', mu: Math.min(sizeMu.Large, speedMu.Slow) },
        { set: 'Mesatar', mu: Math.min(sizeMu.Large, speedMu.Fast) },
        { set: 'Mesatar', mu: Math.min(sizeMu.Medium, speedMu.Normal) },
        { set: 'I_Ulet', mu: Math.min(sizeMu.Small, speedMu.Slow) },
        { set: 'Shumë_I_Ulet', mu: Math.min(sizeMu.Small, speedMu.Fast) },
        { set: 'I_Larte', mu: Math.min(sizeMu.Large, speedMu.Normal) }
    ];

    // Aggregation (using MAX for rules that map to the same set)
    const aggregated = {};
    rules.forEach(r => {
        if (!aggregated[r.set] || r.mu > aggregated[r.set]) {
            aggregated[r.set] = r.mu;
        }
    });

    // Simplified Defuzzification (using MOM logic approx - peak points weighted by mu)
    let totalMu = 0;
    let weightedSum = 0;

    Object.keys(aggregated).forEach(setName => {
        const mu = aggregated[setName];
        if (mu > 0) {
            const bounds = OUTPUT_SETS[setName].bounds;
            const peak = bounds.length === 3 ? bounds[1] : (bounds[1] + bounds[2]) / 2;
            weightedSum += peak * mu;
            totalMu += mu;
        }
    });

    const intensity = totalMu > 0 ? weightedSum / totalMu : 50;

    // Map intensity 0-100 to thickness
    let minThick = 5, maxThick = 25;
    if (method === 'centroid') { minThick = 4; maxThick = 16; }
    else if (method === 'lom') { minThick = 16; maxThick = 64; }

    return minThick + (intensity / 100) * (maxThick - minThick);
};
