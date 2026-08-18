import React, { useState } from "react";
import { Search, AlertCircle, Play } from "lucide-react";

export default function Scanner({ onScan, loading }) {
  const [urlInput, setUrlInput] = useState("");
  const [error, setError] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    setError("");

    const targetUrl = urlInput.trim();

    if (!targetUrl) {
      setError("Please enter a website URL to scan.");
      return;
    }

    // Basic protocol validation
    try {
      const parsed = new URL(targetUrl);
      if (parsed.protocol !== "http:" && parsed.protocol !== "https:") {
        setError("Unsupported protocol. Only HTTP and HTTPS are permitted.");
        return;
      }
    } catch (err) {
      // If it failed parsing, check if prepending https resolves it (friendly auto-correction)
      if (!/^https?:\/\//i.test(targetUrl)) {
        setError("URL must start with http:// or https:// (e.g. https://example.com)");
        return;
      } else {
        setError("Invalid URL format. Please double-check the address.");
        return;
      }
    }

    onScan(targetUrl);
  };

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl">
      <div className="mb-4">
        <h2 className="text-lg font-bold text-white font-outfit">
          Verify Domain Integrity
        </h2>
        <p className="text-xs text-gray-400">
          Enter any URL to run heuristics, WHOIS intelligence, sandboxed browser analysis, and ML threat predictions.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="space-y-3">
        <div className="relative flex items-center">
          <div className="absolute left-4 text-gray-400">
            <Search className="h-5 w-5" />
          </div>
          <input
            type="text"
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            disabled={loading}
            placeholder="https://example.com"
            className="w-full pl-12 pr-32 py-4 bg-dark-bg border border-dark-border rounded-xl text-sm text-white placeholder-gray-500 focus:outline-none focus:border-brand-blue transition-colors duration-150 disabled:opacity-55"
          />
          <button
            type="submit"
            disabled={loading}
            className="absolute right-2 px-6 py-2.5 bg-brand-blue hover:bg-blue-600 active:bg-blue-700 text-white font-semibold rounded-lg text-xs tracking-wider transition-colors duration-150 flex items-center gap-1.5 disabled:opacity-55"
          >
            <Play className="h-3 w-3 fill-current" />
            {loading ? "SCANNING..." : "SCAN NOW"}
          </button>
        </div>

        {error && (
          <div className="flex items-center gap-2 text-xs text-brand-crimson bg-brand-crimson/5 border border-brand-crimson/20 p-3 rounded-lg animate-fadeIn">
            <AlertCircle className="h-4 w-4 shrink-0" />
            <span>{error}</span>
          </div>
        )}
      </form>
    </div>
  );
}
