import React from 'react';

const Hexagon = ({ id, name, type, density, isPredicted, isSelected, isRoute, stepNumber, isStart, isEnd, onClick }) => {
    const getColor = (d) => {
        if (d < 40) return '#10B981'; // Green
        if (d < 75) return '#F59E0B'; // Yellow
        return '#EF4444'; // Red
    };

    const color = getColor(density);
    const isHighDensity = density > 75;

    return (
        <div
            data-hex-id={id}
            role="gridcell"
            tabIndex={0}
            aria-label={`Zone ${id}: ${name || type}, Density ${Math.round(density)}%`}
            className={`relative w-24 h-28 cursor-pointer transition-all duration-700 transform
        ${isPredicted ? 'predictive-state' : ''}
        ${isHighDensity && isPredicted ? 'animate-pulse-density' : ''}
        ${isSelected ? 'scale-110 z-20' : 'hover:scale-105 active:scale-95'}
        ${isRoute ? 'z-10' : ''}
      `}
            onClick={() => onClick(id)}
            onKeyDown={(e) => {
                if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    onClick(id);
                }
            }}
            style={{
                clipPath: 'polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%)',
                backgroundColor: color,
                opacity: isPredicted ? 0.7 : 0.95,
            }}
        >
            {/* Outline Glow for Route */}
            {isRoute && (
                <div className="absolute inset-0 border-2 border-cyan-400 rounded-lg animate-pulse opacity-40"
                    style={{ clipPath: 'polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%)' }} />
            )}

            <div className={`absolute inset-0 flex flex-col items-center justify-center p-2 text-center pointer-events-none ${isPredicted ? 'blur-[0.5px]' : ''}`}>
                {isStart ? (
                    <span className="text-[10px] bg-white text-slate-900 px-2 py-0.5 rounded-full font-black mb-1">YOU</span>
                ) : isEnd ? (
                    <span className="text-[10px] bg-cyan-400 text-slate-900 px-2 py-0.5 rounded-full font-black mb-1">GOAL</span>
                ) : (
                    <span className="text-[10px] uppercase font-bold text-white/50 tracking-wider transition-opacity">{type}</span>
                )}

                <span className="text-sm font-black text-white leading-none">{name || id}</span>

                {!isStart && !isEnd && <span className="text-[10px] font-bold text-white/80 mt-1">{Math.round(density)}%</span>}
            </div>

            {/* Predictive Glow Layer */}
            {isPredicted && (
                <div className="absolute inset-0 bg-white/5 mix-blend-overlay pointer-events-none"
                    style={{ clipPath: 'polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%)' }} />
            )}
        </div>
    );
};

export default Hexagon;
