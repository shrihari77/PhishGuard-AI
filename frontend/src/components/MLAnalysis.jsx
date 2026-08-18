import React from "react";
import { Brain, AlertCircle, CheckCircle } from "lucide-react";

export default function MLAnalysis({ data }) {
  const ml = data.ml_prediction || {};

  if (!ml.available) {
    return (
      <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
        <div className="flex items-center gap-2 border-b border-dark-border pb-3">
          <Brain className="h-5 w-5 text-purple-400" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Machine Learning Analysis
          </h3>
        </div>
        <div className="p-4 rounded-lg bg-brand-crimson/5 border border-brand-crimson/20 text-xs text-brand-crimson flex items-center gap-2">
          <AlertCircle className="h-4 w-4" />
          <span>ML Analysis unavailable: {ml.error || "Model files are not configured."}</span>
        </div>
      </div>
    );
  }

  const isPhishing = ml.prediction === 1;
  const probPercent = Math.round(ml.phishing_probability * 100);

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-dark-border pb-3">
        <div className="flex items-center gap-2">
          <Brain className="h-5 w-5 text-purple-400" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Machine Learning Analysis
          </h3>
        </div>
        <span className="text-[10px] bg-purple-500/10 text-purple-400 px-2 py-0.5 rounded font-bold tracking-wider">
          {ml.model}
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Outcome Class */}
        <div className="p-4 rounded-xl bg-dark-bg border border-dark-border flex flex-col justify-center">
          <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider mb-1">
            Classification Outcome
          </span>
          <div className="flex items-center gap-2">
            {isPhishing ? (
              <>
                <AlertCircle className="h-5 w-5 text-brand-crimson shrink-0" />
                <span className="text-base font-extrabold text-brand-crimson">
                  SUSPICIOUS / PHISHING
                </span>
              </>
            ) : (
              <>
                <CheckCircle className="h-5 w-5 text-brand-emerald shrink-0" />
                <span className="text-base font-extrabold text-brand-emerald">
                  LEGITIMATE / BENIGN
                </span>
              </>
            )}
          </div>
        </div>

        {/* Probability */}
        <div className="p-4 rounded-xl bg-dark-bg border border-dark-border flex flex-col justify-center">
          <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider mb-1">
            ML Threat Probability
          </span>
          <div className="flex items-end justify-between">
            <span className="text-2xl font-black text-white leading-none">
              {probPercent}%
            </span>
            <div className="w-24 bg-dark-accent/40 h-2 rounded-full overflow-hidden border border-dark-border mb-1">
              <div
                className={`h-full rounded-full ${
                  isPhishing ? "bg-brand-crimson" : "bg-brand-emerald"
                }`}
                style={{ width: `${probPercent}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      <div className="p-3 bg-dark-bg/60 border border-dark-border rounded-lg text-[10px] text-gray-400 italic">
        * Note: ML probability is a standalone structural classification signal. The overall PhishGuard Threat Score incorporates live DNS, SSL, and visual components.
      </div>
    </div>
  );
}
