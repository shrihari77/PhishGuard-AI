import React, { useState } from "react";
import { Image, AlertCircle, RefreshCw } from "lucide-react";
import { getScreenshotUrl } from "../utils/api";

export default function ScreenshotViewer({ scanId, available }) {
  const [error, setError] = useState(false);
  const [loading, setLoading] = useState(true);

  if (!available || !scanId) {
    return (
      <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
        <div className="flex items-center gap-2 border-b border-dark-border pb-3">
          <Image className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Captured Webpage View
          </h3>
        </div>
        <div className="p-8 border border-dashed border-dark-border rounded-xl flex flex-col items-center justify-center text-center text-gray-500">
          <AlertCircle className="h-8 w-8 text-gray-600 mb-2" />
          <p className="text-xs">No screenshot available for this scan.</p>
          <p className="text-[10px] text-gray-600 mt-1">Acquisition may have failed or domain safety check blocked loading.</p>
        </div>
      </div>
    );
  }

  const imageUrl = getScreenshotUrl(scanId);

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-dark-border pb-3">
        <div className="flex items-center gap-2">
          <Image className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Captured Webpage View
          </h3>
        </div>
        <span className="text-[9px] bg-brand-blue/10 text-brand-blue px-2 py-0.5 rounded font-black tracking-wider border border-brand-blue/20">
          SECURE SANDBOX VIEW
        </span>
      </div>

      <div className="relative border border-dark-border rounded-xl overflow-hidden bg-black max-h-[300px] flex items-center justify-center">
        {loading && !error && (
          <div className="absolute inset-0 flex flex-col items-center justify-center bg-dark-card text-gray-400 gap-2">
            <RefreshCw className="h-5 w-5 animate-spin text-brand-cyan" />
            <span className="text-[10px] font-mono">LOADING IMAGES...</span>
          </div>
        )}

        {error ? (
          <div className="p-8 flex flex-col items-center justify-center text-center text-gray-500">
            <AlertCircle className="h-8 w-8 text-brand-crimson mb-2" />
            <p className="text-xs text-brand-crimson font-semibold">Failed to load screenshot image</p>
            <p className="text-[10px] text-gray-600 mt-1">File may have been cleaned up by the server policy.</p>
          </div>
        ) : (
          <img
            src={imageUrl}
            alt="Webpage Scan Screenshot"
            onLoad={() => setLoading(false)}
            onError={() => {
              setError(true);
              setLoading(false);
            }}
            className="w-full object-contain max-h-[300px] transition-all duration-300 hover:scale-[1.02]"
          />
        )}
      </div>
    </div>
  );
}
