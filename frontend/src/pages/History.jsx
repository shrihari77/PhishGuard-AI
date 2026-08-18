import React, { useEffect, useState } from "react";
import ScanHistoryTable from "../components/ScanHistoryTable";
import { getScanHistory } from "../utils/api";
import { AlertCircle, RefreshCw } from "lucide-react";

export default function History() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchHistory = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getScanHistory();
      setHistory(data);
    } catch (err) {
      console.error(err);
      setError("Failed to retrieve historical scans from the local database.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  return (
    <div className="space-y-6 animate-fadeIn">
      <div>
        <h2 className="text-2xl font-black text-white font-outfit uppercase tracking-wider">
          Scan History logs
        </h2>
        <p className="text-sm text-gray-400">
          Review and audit threat signatures resolved from past security runs.
        </p>
      </div>

      {loading ? (
        <div className="flex flex-col items-center justify-center p-12 text-gray-500 gap-2">
          <RefreshCw className="h-6 w-6 animate-spin text-brand-cyan" />
          <span className="text-xs font-mono">RETRIEVING HISTORY LOGS...</span>
        </div>
      ) : error ? (
        <div className="p-4 bg-brand-crimson/10 border border-brand-crimson/30 rounded-xl text-xs text-brand-crimson flex items-center gap-2 max-w-lg mx-auto">
          <AlertCircle className="h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      ) : history.length === 0 ? (
        <div className="p-12 border border-dashed border-dark-border rounded-2xl text-center text-gray-500 text-xs">
          No scan history available. Run a new scan from the Dashboard to populate the database.
        </div>
      ) : (
        <ScanHistoryTable history={history} onRefresh={fetchHistory} />
      )}
    </div>
  );
}
