import React from "react";

export default function RiskBadge({ score }) {
  const getBadgeDetails = () => {
    if (score <= 24) {
      return {
        label: "SAFE",
        style: "bg-brand-emerald/10 text-brand-emerald border-brand-emerald/20"
      };
    } else if (score <= 49) {
      return {
        label: "SUSPICIOUS",
        style: "bg-brand-amber/10 text-brand-amber border-brand-amber/20"
      };
    } else if (score <= 74) {
      return {
        label: "HIGH",
        style: "bg-orange-500/10 text-orange-500 border-orange-500/20"
      };
    } else {
      return {
        label: "CRITICAL",
        style: "bg-brand-crimson/10 text-brand-crimson border-brand-crimson/20"
      };
    }
  };

  const badge = getBadgeDetails();

  return (
    <span className={`px-2 py-0.5 rounded text-[10px] font-black border tracking-wider inline-block ${badge.style}`}>
      {badge.label}
    </span>
  );
}
