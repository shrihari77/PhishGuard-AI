import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import { ArrowLeft, RefreshCw, AlertCircle, ShieldCheck } from "lucide-react";
import { getScan } from "../utils/api";
import RiskGauge from "../components/RiskGauge";
import WarningList from "../components/WarningList";
import MLAnalysis from "../components/MLAnalysis";
import VisualCompare from "../components/VisualCompare";
import SecuritySignals from "../components/SecuritySignals";
import ScreenshotViewer from "../components/ScreenshotViewer";
import PageAnalysis from "../components/PageAnalysis";
import DomainInfo from "../components/DomainInfo";
import DNSInfo from "../components/DNSInfo";
import SSLInfo from "../components/SSLInfo";

export default function ScanDetail() {
  const { id } = useParams();
  const [scan, setScan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchScanDetails = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getScan(id);
      setScan(data);
    } catch (err) {
      console.error(err);
      setError("Failed to load details for the requested scan ID. Record may not exist.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = (format) => {
    const baseUrl = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";
    window.open(`${baseUrl}/api/v1/scans/${id}/report?format=${format}`, "_blank");
  };

  useEffect(() => {
    if (id) {
      fetchScanDetails();
    }
  }, [id]);

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Back Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-dark-border/40 pb-4">
        <div className="flex items-center gap-4">
          <Link
            to="/history"
            className="flex items-center justify-center p-2 rounded-lg border border-dark-border bg-dark-card hover:bg-dark-accent/30 text-gray-400 hover:text-white transition-colors"
          >
            <ArrowLeft className="h-4 w-4" />
          </Link>
          <div>
            <h2 className="text-xl font-black text-white font-outfit uppercase tracking-wider">
              Detailed Scan Report
            </h2>
            <p className="text-xs text-gray-400">
              UUID: <span className="font-mono text-brand-cyan">{id}</span>
            </p>
          </div>
        </div>

        {/* Report Download Buttons */}
        {scan && (
          <div className="flex items-center gap-2">
            <span className="text-[10px] text-gray-500 font-bold uppercase tracking-wider mr-1">Download:</span>
            <button
              onClick={() => handleDownload("json")}
              className="px-3 py-1.5 bg-dark-card hover:bg-dark-accent/30 border border-dark-border text-gray-400 hover:text-white font-mono text-xs font-bold rounded-lg transition-colors"
            >
              JSON
            </button>
            <button
              onClick={() => handleDownload("csv")}
              className="px-3 py-1.5 bg-dark-card hover:bg-dark-accent/30 border border-dark-border text-gray-400 hover:text-white font-mono text-xs font-bold rounded-lg transition-colors"
            >
              CSV
            </button>
            <button
              onClick={() => handleDownload("pdf")}
              className="px-3 py-1.5 bg-brand-blue/10 hover:bg-brand-blue/20 border border-brand-blue/30 text-brand-cyan font-mono text-xs font-bold rounded-lg transition-colors"
            >
              PDF REPORT
            </button>
          </div>
        )}
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center p-12 text-gray-500 gap-2">
          <RefreshCw className="h-6 w-6 animate-spin text-brand-cyan" />
          <span className="text-xs font-mono">LOADING REPORT METRICS...</span>
        </div>
      ) : error ? (
        <div className="p-4 bg-brand-crimson/10 border border-brand-crimson/30 rounded-xl text-xs text-brand-crimson flex items-center gap-2 max-w-lg mx-auto">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      ) : scan ? (
        <div className="space-y-8 animate-fadeIn">
          {/* Target Host Details Banner */}
          <div className="bg-dark-card border border-dark-border p-5 rounded-2xl flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider">Scanned Target URL</p>
              <p className="text-sm font-semibold text-white font-mono truncate max-w-lg mt-0.5">{scan.normalized_url}</p>
            </div>
            <div className="text-left md:text-right">
              <p className="text-[10px] text-gray-500 font-bold uppercase tracking-wider">Registered Domain</p>
              <p className="text-xs font-bold text-brand-cyan mt-0.5">{scan.domain}</p>
            </div>
          </div>

          {/* Results Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            {/* Column 1 - Left side */}
            <div className="lg:col-span-5 space-y-8">
              <RiskGauge
                score={scan.risk_analysis?.final_score || 0}
                level={scan.risk_analysis?.risk_level || "SAFE"}
              />
              <WarningList
                warnings={scan.warnings}
                reasons={scan.risk_analysis?.risk_explanations}
              />
              <MLAnalysis data={scan} />
              <VisualCompare data={scan} />
            </div>


            {/* Column 2 - Right side */}
            <div className="lg:col-span-7 space-y-8">
              <SecuritySignals data={scan} />
              <ScreenshotViewer
                scanId={scan.id}
                available={scan.screenshot?.available}
              />
              <PageAnalysis data={scan} />
            </div>
          </div>

          {/* Technical Details (Always visible on details report page) */}
          <div className="border border-dark-border rounded-2xl bg-dark-card overflow-hidden">
            <div className="flex items-center gap-2 p-5 border-b border-dark-border bg-dark-bg/10">
              <ShieldCheck className="h-5 w-5 text-brand-cyan" />
              <h4 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
                Technical Resolution Details
              </h4>
            </div>
            <div className="p-6 grid grid-cols-1 md:grid-cols-3 gap-6">
              <DomainInfo data={scan} />
              <DNSInfo data={scan} />
              <SSLInfo data={scan} />
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}
