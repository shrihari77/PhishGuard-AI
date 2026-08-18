import React, { useState } from "react";
import Scanner from "../components/Scanner";
import LoadingScanner from "../components/LoadingScanner";
import RiskGauge from "../components/RiskGauge";
import SecuritySignals from "../components/SecuritySignals";
import WarningList from "../components/WarningList";
import MLAnalysis from "../components/MLAnalysis";
import ScreenshotViewer from "../components/ScreenshotViewer";
import PageAnalysis from "../components/PageAnalysis";
import VisualCompare from "../components/VisualCompare";
import DomainInfo from "../components/DomainInfo";
import DNSInfo from "../components/DNSInfo";
import SSLInfo from "../components/SSLInfo";
import { analyzeUrl, analyzeDemo } from "../utils/api";
import { ShieldCheck, AlertOctagon, ChevronDown, ChevronUp, Layers } from "lucide-react";

export default function Dashboard() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [showTechnical, setShowTechnical] = useState(false);

  const handleScan = async (url) => {
    setLoading(true);
    setResult(null);
    setError(null);
    setShowTechnical(false);

    try {
      const data = await analyzeUrl(url);
      setResult(data);
    } catch (err) {
      console.error(err);
      let errMsg = "An unexpected error occurred during analysis.";
      if (err.response && err.response.data && err.response.data.detail) {
        errMsg = err.response.data.detail;
      }
      setError(errMsg);
    } finally {
      setLoading(false);
    }
  };

  const handleDemoScan = async (fixtureName) => {
    setLoading(true);
    setResult(null);
    setError(null);
    setShowTechnical(false);

    try {
      const data = await analyzeDemo(fixtureName);
      setResult(data);
    } catch (err) {
      console.error(err);
      let errMsg = "An unexpected error occurred during demo analysis.";
      if (err.response && err.response.data && err.response.data.detail) {
        errMsg = err.response.data.detail;
      }
      setError(errMsg);
    } finally {
      setLoading(false);
    }
  };

  const getFriendlyError = (err) => {
    if (err.includes("Unsafe target IP") || err.includes("private/internal network")) {
      return "Scan blocked for security reasons. The requested address resolves to a private or internal network, which is blocked by our SSRF validator.";
    }
    if (err.includes("Unsupported scheme")) {
      return "Scan blocked. Only standard HTTP and HTTPS web schemes are permitted.";
    }
    if (err.includes("timed out") || err.includes("Timeout")) {
      return "Scan request timed out. The web server took too long to resolve or establish connection.";
    }
    return err;
  };

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Welcome Hero */}
      <div className="text-center md:text-left space-y-2">
        <h2 className="text-2xl font-black text-white font-outfit uppercase tracking-wider">
          PhishGuard Security Dashboard
        </h2>
        <p className="text-sm text-gray-400 max-w-2xl">
          SIH Demonstration Node evaluating domain registration ages, active DNS mappings, valid SSL chains, sandboxed visuals, and Random Forest machine learning models.
        </p>
      </div>

      {/* Main Scanner Input */}
      <div className="space-y-4">
        <Scanner onScan={handleScan} loading={loading} />
        
        {/* Controlled Demo Selector Panel */}
        <div className="bg-dark-card/50 border border-dark-border/40 p-4 rounded-xl max-w-2xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-gray-400 text-xs">
            <Layers className="h-4 w-4 text-brand-blue shrink-0" />
            <span className="font-bold uppercase tracking-wider text-[10px]">SIH Offline Demo Targets:</span>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => handleDemoScan("paypal-legit")}
              disabled={loading}
              className="px-3 py-1.5 bg-dark-bg hover:bg-dark-accent/40 border border-dark-border hover:border-brand-emerald/30 text-gray-400 hover:text-white text-xs font-bold rounded-lg transition-all"
            >
              PayPal Official
            </button>
            <button
              onClick={() => handleDemoScan("paypal-spoof")}
              disabled={loading}
              className="px-3 py-1.5 bg-dark-bg hover:bg-dark-accent/40 border border-dark-border hover:border-brand-crimson/30 text-gray-400 hover:text-white text-xs font-bold rounded-lg transition-all"
            >
              PayPal Spoof
            </button>
            <button
              onClick={() => handleDemoScan("unrelated")}
              disabled={loading}
              className="px-3 py-1.5 bg-dark-bg hover:bg-dark-accent/40 border border-dark-border hover:border-gray-500 text-gray-400 hover:text-white text-xs font-bold rounded-lg transition-all"
            >
              Unrelated Site
            </button>
          </div>
        </div>
      </div>

      {/* Loading Terminal */}
      {loading && (
        <div className="py-6">
          <LoadingScanner />
        </div>
      )}

      {/* API Error Notification */}
      {error && (
        <div className="p-6 bg-brand-crimson/10 border border-brand-crimson/30 rounded-2xl flex items-start gap-4 max-w-2xl mx-auto shadow-lg">
          <AlertOctagon className="h-6 w-6 text-brand-crimson shrink-0 mt-0.5" />
          <div className="space-y-1">
            <h4 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
              Detection Scan Interrupted
            </h4>
            <p className="text-xs text-gray-300">
              {getFriendlyError(error)}
            </p>
          </div>
        </div>
      )}

      {/* Scan Results Layout */}
      {result && (
        <div className="space-y-8 animate-fadeIn">
          {/* Main Results Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            {/* Column 1 - Left Side Indicators */}
            <div className="lg:col-span-5 space-y-8">
              <RiskGauge
                score={result.risk_analysis?.final_score || 0}
                level={result.risk_analysis?.risk_level || "SAFE"}
              />
              <WarningList
                warnings={result.warnings}
                reasons={result.risk_analysis?.risk_explanations}
              />
              <MLAnalysis data={result} />
              <VisualCompare data={result} />
            </div>


            {/* Column 2 - Right Side Signals */}
            <div className="lg:col-span-7 space-y-8">
              <SecuritySignals data={result} />
              <ScreenshotViewer
                scanId={result.id}
                available={result.screenshot?.available}
              />
              <PageAnalysis data={result} />
            </div>
          </div>

          {/* Collapsible Technical Details Panel */}
          <div className="border border-dark-border rounded-2xl bg-dark-card overflow-hidden">
            <button
              onClick={() => setShowTechnical(!showTechnical)}
              className="w-full flex items-center justify-between p-5 hover:bg-dark-accent/10 transition-colors text-left"
            >
              <div className="flex items-center gap-2">
                <ShieldCheck className="h-5 w-5 text-brand-cyan" />
                <h4 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
                  Technical Resolution Details
                </h4>
              </div>
              {showTechnical ? (
                <ChevronUp className="h-4 w-4 text-gray-400" />
              ) : (
                <ChevronDown className="h-4 w-4 text-gray-400" />
              )}
            </button>

            {showTechnical && (
              <div className="p-6 border-t border-dark-border bg-dark-bg/25 grid grid-cols-1 md:grid-cols-3 gap-6 animate-fadeIn">
                <DomainInfo data={result} />
                <DNSInfo data={result} />
                <SSLInfo data={result} />
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
