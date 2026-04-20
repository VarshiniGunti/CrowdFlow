import React from 'react';
import Hexagon from './Hexagon';

const Map = ({ zones, predictions, isPredicted, selectedZone, onZoneClick, route }) => {
    const displayZones = isPredicted ? predictions : zones;
    const containerRef = React.useRef(null);
    const [coords, setCoords] = React.useState({});

    // Update coordinates when map renders or route changes
    React.useLayoutEffect(() => {
        if (!containerRef.current) return;
        const hexes = containerRef.current.querySelectorAll('[data-hex-id]');
        const newCoords = {};
        hexes.forEach(hex => {
            const id = hex.getAttribute('data-hex-id');
            const rect = hex.getBoundingClientRect();
            const parentRect = containerRef.current.getBoundingClientRect();
            newCoords[id] = {
                x: rect.left - parentRect.left + rect.width / 2,
                y: rect.top - parentRect.top + rect.height / 2
            };
        });
        setCoords(newCoords);
    }, [displayZones, isPredicted]);

    return (
        <div ref={containerRef} className="relative flex-1 flex items-center justify-center overflow-auto p-12" role="grid" aria-label="Stadium heatmap grid">
            <div className="grid grid-cols-5 gap-y-4 gap-x-2">
                {displayZones.map((zone, index) => {
                    const originalZone = zones.find(z => z.id === zone.id);
                    const isRoute = route?.includes(zone.id);
                    const isStart = route && route[0] === zone.id;
                    const isEnd = route && route[route.length - 1] === zone.id;

                    return (
                        <div
                            key={zone.id}
                            data-hex-id={zone.id}
                            className={`transition-all duration-500 ${index % 10 >= 5 ? 'translate-x-12 -mt-8' : ''}`}
                        >
                            <Hexagon
                                {...zone}
                                type={originalZone?.type}
                                density={isPredicted ? (zone.predicted_density || 0) : (zone.current_density || 0)}
                                isPredicted={isPredicted}
                                isSelected={selectedZone === zone.id}
                                isRoute={isRoute}
                                isStart={isStart}
                                isEnd={isEnd}
                                onClick={onZoneClick}
                            />
                        </div>
                    );
                })}
            </div>

            {/* Route Visualization SVG Layer */}
            {route && route.length > 1 && Object.keys(coords).length > 0 && (
                <svg className="absolute inset-0 pointer-events-none z-10" style={{ width: '100%', height: '100%' }}>
                    <defs>
                        <filter id="route-glow">
                            <feGaussianBlur stdDeviation="4" result="coloredBlur" />
                            <feMerge>
                                <feMergeNode in="coloredBlur" />
                                <feMergeNode in="SourceGraphic" />
                            </feMerge>
                        </filter>
                    </defs>

                    <AnimatedPath
                        route={route}
                        coords={coords}
                    />
                </svg>
            )}
        </div>
    );
};

// Internal component for the animated path
const AnimatedPath = ({ route, coords }) => {
    const activeCoords = route
        .filter(id => coords[id])
        .map(id => coords[id]);

    if (activeCoords.length < 2) return null;

    // Generate path string using quadratic Bézier curves for smoothness
    let pathData = `M ${activeCoords[0].x},${activeCoords[0].y}`;

    for (let i = 0; i < activeCoords.length - 1; i++) {
        const current = activeCoords[i];
        const next = activeCoords[i + 1];
        const midX = (current.x + next.x) / 2;
        const midY = (current.y + next.y) / 2;

        // Use midpoint as a control point or a target for a smoother flow
        if (i === 0) {
            pathData += ` Q ${current.x},${current.y} ${midX},${midY}`;
        } else {
            pathData += ` T ${midX},${midY}`; // Smooth continuation
        }

        // Final segment to the actual node center
        if (i === activeCoords.length - 2) {
            pathData += ` L ${next.x},${next.y}`;
        }
    }

    return (
        <>
            {/* Background Glow Path */}
            <path
                d={pathData}
                fill="none"
                stroke="rgba(34, 211, 238, 0.25)"
                strokeWidth="12"
                strokeLinecap="round"
                strokeLinejoin="round"
            />

            {/* Main Path */}
            <path
                d={pathData}
                fill="none"
                stroke="#22d3ee"
                strokeWidth="4"
                strokeLinecap="round"
                strokeLinejoin="round"
                filter="url(#route-glow)"
                className="animate-route-path"
            />
        </>
    );
};

export default Map;
