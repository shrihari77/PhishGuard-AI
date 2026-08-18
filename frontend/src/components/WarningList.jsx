import React from "react";
import { AlertCircle, ShieldAlert, FileWarning } from "lucide-react";

export default function WarningList({ warnings, reasons }) {
  const hasWarnings = (warnings && warnings.length > 0) || (reasons && reasons.length > 0);

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center gap-2 border-b border-dark-border pb-3">
        <ShieldAlert className="h-5 w-5 text-brand-amber" />
        <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
          Threat Warnings & Analysis Reasons
        </h3>
      </div>

      {!hasWarnings ? (
        <div className="p-4 bg-brand-emerald/5 border border-brand-emerald/20 text-xs text-brand-emerald rounded-lg">
          ✓ No suspicious characteristics or configuration warnings detected.
        </div>
      ) : (
        <div className="space-y-3">
          {/* Reasons */}
          {reasons && reasons.map((reason, idx) => (
            <div
              key={`reason-${idx}`}
              className="flex items-start gap-3 p-3 rounded-lg bg-dark-bg border-l-4 border-brand-blue"
            >
              <AlertCircle className="h-4 w-4 text-brand-blue shrink-0 mt-0.5" />
              <div className="text-xs">
                <p className="font-semibold text-gray-200">Analysis Indicator</p>
                <p className="text-gray-400 mt-0.5">{reason}</p>
              </div>
            </div>
          ))}

          {/* Warnings */}
          {warnings && warnings.map((warning, idx) => {
            // warning structure is usually {feature, value, explanation}
            const explanation = typeof warning === "string" ? warning : warning.explanation;
            const feature = typeof warning === "string" ? "Flagged Threat" : warning.feature;
            return (
              <div
                key={`warning-${idx}`}
                className="flex items-start gap-3 p-3 rounded-lg bg-dark-bg border-l-4 border-brand-crimson"
              >
                <FileWarning className="h-4 w-4 text-brand-crimson shrink-0 mt-0.5" />
                <div className="text-xs">
                  <p className="font-bold text-gray-200 uppercase tracking-wide text-[10px]">
                    {feature.replace(/_/g, " ")}
                  </p>
                  <p className="text-gray-400 mt-0.5">{explanation}</p>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
