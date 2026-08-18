import React from "react";

export default function RiskGauge({ score, level }) {
  // Determine color theme based on score/level
  const getTheme = () => {
    if (score <= 24) {
      return {
        text: "text-brand-emerald",
        bg: "bg-brand-emerald/10",
        border: "border-brand-emerald/20",
        stroke: "#10B981",
        label: "SAFE",
        desc: "Low probability of phishing behavior detected."
      };
    } else if (score <= 49) {
      return {
        text: "text-brand-amber",
        bg: "bg-brand-amber/10",
        border: "border-brand-amber/20",
        stroke: "#F59E0B",
        label: "SUSPICIOUS",
        desc: "Requires caution. Contains minor threat characteristics."
      };
    } else if (score <= 74) {
      return {
        text: "text-orange-500",
        bg: "bg-orange-500/10",
        border: "border-orange-500/20",
        stroke: "#F97316",
        label: "HIGH RISK",
        desc: "High probability of threat lookalike characteristics."
      };
    } else {
      return {
        text: "text-brand-crimson",
        bg: "bg-brand-crimson/10",
        border: "border-brand-crimson/20",
        stroke: "#EF4444",
        label: "PHISHING LIKELY",
        desc: "Critical risk! Structural, domain age, or model predictions strongly match phishing models."
      };
    }
  };

  const theme = getTheme();
  
  // Radial SVG Math
  const radius = 50;
  const circumference = 2 * Math.PI * radius;
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <div className={`bg-dark-card border rounded-2xl p-6 flex flex-col items-center justify-center text-center shadow-xl ${theme.border}`}>
      <span className="text-[10px] font-bold text-gray-500 uppercase tracking-widest mb-4">
        Multi-Signal Threat Index
      </span>

      {/* SVG Radial Gauge */}
      <div className="relative flex items-center justify-center w-36 h-36">
        <svg className="w-full h-full transform -rotate-90">
          {/* Base track */}
          <circle
            cx="72"
            cy="72"
            r={radius}
            className="stroke-dark-border"
            strokeWidth="8"
            fill="transparent"
          />
          {/* Filled track */}
          <circle
            cx="72"
            cy="72"
            r={radius}
            stroke={theme.stroke}
            strokeWidth="10"
            fill="transparent"
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            className="transition-all duration-700 ease-out"
          />
        </svg>
        <div className="absolute flex flex-col items-center justify-center">
          <span className="text-3xl font-extrabold text-white font-outfit">
            {score}
          </span>
          <span className="text-[10px] text-gray-400 font-medium">OF 100</span>
        </div>
      </div>

      {/* Severity Badge */}
      <div className={`mt-6 px-4 py-1.5 rounded-full text-xs font-black tracking-widest ${theme.text} ${theme.bg} border ${theme.border}`}>
        {theme.label}
      </div>

      <p className="mt-4 text-xs text-gray-400 max-w-xs">
        {theme.desc}
      </p>
    </div>
  );
}
