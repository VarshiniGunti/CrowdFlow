import React from 'react';
import { Target, Utensils, DoorOpen, Bath, Zap } from 'lucide-react';

const AIRecommendation = ({ recommendation }) => {
    if (!recommendation) return null;

    const { text, confidence, urgency } = recommendation;

    return (
        <div className="glass rounded-3xl p-6 w-full max-w-sm border border-white/20 animate-in fade-in slide-in-from-right duration-500">
            <div className="flex items-center gap-2 mb-4">
                <div className="p-2 rounded-xl bg-blue-500/20 text-blue-400">
                    <Zap size={20} />
                </div>
                <h3 className="font-bold text-lg">AI Recommendation</h3>
            </div>

            <p className="text-white/80 text-sm leading-relaxed mb-6">
                {text}
            </p>

            <div className="grid grid-cols-2 gap-4 mb-6">
                <div className="space-y-1">
                    <span className="text-[10px] uppercase tracking-wider text-white/40">Confidence</span>
                    <div className="flex items-center gap-2">
                        <div className="h-1.5 flex-1 bg-white/10 rounded-full overflow-hidden">
                            <div
                                className={`h-full ${confidence === 'High' ? 'bg-green-500' : 'bg-yellow-500'}`}
                                style={{ width: confidence === 'High' ? '95%' : '70%' }}
                            />
                        </div>
                        <span className="text-xs font-bold">{confidence}</span>
                    </div>
                </div>
                <div className="space-y-1">
                    <span className="text-[10px] uppercase tracking-wider text-white/40">Urgency</span>
                    <div className="text-sm font-bold text-red-400">
                        {urgency}
                    </div>
                </div>
            </div>

            <button className="w-full py-3 bg-white text-slate-900 rounded-xl font-bold flex items-center justify-center gap-2 hover:bg-slate-100 transition-colors">
                Follow Optimal Path
            </button>
        </div>
    );
};

export default AIRecommendation;
