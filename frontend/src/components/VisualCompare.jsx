import React, { useState } from "react";
import { Copy, AlertCircle, CheckCircle, Image, ArrowRight } from "lucide-react";
import { getScreenshotUrl, getReferenceScreenshotUrl } from "../utils/api";

export default function VisualCompare({ data }) {
  const brand = data.brand_analysis || {};
  const visual = data.visual_similarity || {};
  const dom = data.dom_similarity || {};
  const sim = data.similarity_analysis || {};

  const [tLoading, setTLoading] = useState(true);
  const [rLoading, setRLoading] = useState(true);
  const [tError, setTError] = useState(false);
  const [rError, setRError] = useState(false);

  const isMatched = brand.candidate_brand && visual.available && dom.available;

  if (!isMatched) {
    return (
      <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
        <div className="flex items-center gap-2 border-b border-dark-border pb-3">
          <Copy className="h-5 w-5 text-gray-500" />
          <h3 className="text-sm font-bold text-gray-400 uppercase tracking-wider font-outfit">
            Visual Brand Similarity Comparison
          </h3>
        </div>
        <div className="p-8 border border-dashed border-dark-border rounded-xl flex flex-col items-center justify-center text-center text-gray-500 bg-dark-bg/20">
          <AlertCircle className="h-6 w-6 text-gray-600 mb-2" />
          <p className="text-xs font-semibold text-gray-400">No Reference Brand Matched</p>
          <p className="text-[10px] text-gray-600 mt-1 max-w-xs">
            This URL did not trigger candidate brand matching rules. Visual comparisons are only initiated for suspected spoof targets.
          </p>
        </div>
      </div>
    );
  }

  const targetImg = getScreenshotUrl(data.id);
  const referenceImg = getReferenceScreenshotUrl(data.id);
  const score = Math.round(sim.combined_score || 0);

  // Map score to color
  const getScoreColor = (val) => {
    if (val >= 80) return "text-brand-crimson bg-brand-crimson/10 border-brand-crimson/20";
    if (val >= 50) return "text-brand-amber bg-brand-amber/10 border-brand-amber/20";
    return "text-brand-emerald bg-brand-emerald/10 border-brand-emerald/20";
  };

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between border-b border-dark-border pb-3 gap-2">
        <div className="flex items-center gap-2">
          <Copy className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Visual Brand Analysis
          </h3>
        </div>
        <span className={`px-2.5 py-0.5 rounded text-[10px] font-black border tracking-widest ${getScoreColor(score)}`}>
          SIMILARITY: {score}%
        </span>
      </div>

      {/* Brand Match Details Grid */}
      <div className="grid grid-cols-3 gap-4 text-center">
        <div className="bg-dark-bg p-3 rounded-lg border border-dark-border">
          <span className="text-[9px] text-gray-500 font-bold block uppercase tracking-wider">Candidate Brand</span>
          <span className="text-xs font-extrabold text-white">{brand.candidate_brand}</span>
        </div>
        <div className="bg-dark-bg p-3 rounded-lg border border-dark-border">
          <span className="text-[9px] text-gray-500 font-bold block uppercase tracking-wider">Reference Domain</span>
          <span className="text-xs font-mono text-brand-cyan truncate block">{brand.reference_domain}</span>
        </div>
        <div className="bg-dark-bg p-3 rounded-lg border border-dark-border">
          <span className="text-[9px] text-gray-500 font-bold block uppercase tracking-wider">DOM Matching</span>
          <span className="text-xs font-mono text-brand-emerald font-bold">{dom.score}%</span>
        </div>
      </div>

      {/* Side-by-Side Screenshots */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Reference Website */}
        <div className="space-y-1.5">
          <div className="flex items-center justify-between text-[10px] text-gray-500 font-bold uppercase tracking-wider px-1">
            <span>OFFICIAL REFERENCE</span>
            <span className="text-brand-emerald">TRUSTED SOURCE</span>
          </div>
          <div className="relative border border-dark-border rounded-xl overflow-hidden bg-black h-40 flex items-center justify-center">
            {rLoading && !rError && (
              <div className="absolute inset-0 flex items-center justify-center bg-dark-card text-gray-400 text-[10px]">
                Loading Reference...
              </div>
            )}
            {rError ? (
              <div className="text-[10px] text-gray-500 flex flex-col items-center">
                <AlertCircle className="h-6 w-6 text-gray-600 mb-1" />
                Reference Unavailable
              </div>
            ) : (
              <img
                src={referenceImg}
                alt="Reference Screenshot"
                onLoad={() => setRLoading(false)}
                onError={() => {
                  setRError(true);
                  setRLoading(false);
                }}
                className="w-full h-full object-cover object-top"
              />
            )}
          </div>
        </div>

        {/* Scanned Target Website */}
        <div className="space-y-1.5">
          <div className="flex items-center justify-between text-[10px] text-gray-500 font-bold uppercase tracking-wider px-1">
            <span>SCANNED TARGET SITE</span>
            <span className="text-brand-crimson">SUSPECT PAGE</span>
          </div>
          <div className="relative border border-dark-border rounded-xl overflow-hidden bg-black h-40 flex items-center justify-center">
            {tLoading && !tError && (
              <div className="absolute inset-0 flex items-center justify-center bg-dark-card text-gray-400 text-[10px]">
                Loading Target...
              </div>
            )}
            {tError ? (
              <div className="text-[10px] text-gray-500 flex flex-col items-center">
                <AlertCircle className="h-6 w-6 text-gray-600 mb-1" />
                Target Image Unavailable
              </div>
            ) : (
              <img
                src={targetImg}
                alt="Target Screenshot"
                onLoad={() => setTLoading(false)}
                onError={() => {
                  setTError(true);
                  setTLoading(false);
                }}
                className="w-full h-full object-cover object-top"
              />
            )}
          </div>
        </div>
      </div>

      {/* Numerical breakdown */}
      <div className="bg-dark-bg p-4 rounded-xl border border-dark-border space-y-3">
        <h4 className="text-[10px] text-gray-500 font-bold uppercase tracking-widest">Similarity Resolution Metrics</h4>
        
        <div className="grid grid-cols-3 gap-3 text-center">
          <div>
            <span className="text-[9px] text-gray-500 block uppercase font-mono">SSIM Score</span>
            <span className="text-xs text-white font-mono font-bold">{Math.round(visual.ssim_score * 100)}%</span>
          </div>
          <div>
            <span className="text-[9px] text-gray-500 block uppercase font-mono">Color Histogram</span>
            <span className="text-xs text-white font-mono font-bold">{Math.round(visual.histogram_similarity * 100)}%</span>
          </div>
          <div>
            <span className="text-[9px] text-gray-500 block uppercase font-mono">Combined Index</span>
            <span className="text-xs text-brand-cyan font-mono font-black">{score}%</span>
          </div>
        </div>
      </div>

      {/* Why this matters explanation */}
      <div className="space-y-2">
        <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider block">Why this matters</span>
        
        <div className="space-y-1.5">
          {score >= 60 && (
            <div className="flex items-start gap-2 text-xs text-brand-crimson bg-brand-crimson/5 border border-brand-crimson/10 p-2.5 rounded-lg">
              <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
              <div>
                <p className="font-bold uppercase text-[9px] tracking-wider">Impersonation Risk Identified</p>
                <p className="text-gray-400 mt-0.5">
                  The visual layout matches the registered reference target. This suggests a spoof page designed to imitate the look and feel of {brand.candidate_brand}.
                </p>
              </div>
            </div>
          )}

          {dom.matched_features && dom.matched_features.slice(0, 3).map((feat, idx) => (
            <div key={idx} className="flex items-center gap-2 text-xs text-brand-emerald">
              <CheckCircle className="h-4 w-4 shrink-0 text-brand-emerald" />
              <span className="text-gray-300">{feat}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
