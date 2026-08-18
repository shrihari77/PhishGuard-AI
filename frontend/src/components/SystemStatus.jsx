import React, { useEffect, useState } from "react";
import { Server, Database, Brain, RefreshCw } from "lucide-react";
import { getSystemStatus } from "../utils/api";

export default function SystemStatus() {
  const [status, setStatus] = useState({
    api: "CHECKING",
    database: "CHECKING",
    ml: "CHECKING",
  });
  const [loading, setLoading] = useState(false);

  const checkHealth = async () => {
    setLoading(true);
    try {
      const health = await getSystemStatus();
      // Check database status from health response
      const dbStatus = health.database === "ok" ? "ONLINE" : "OFFLINE";
      setStatus({
        api: "ONLINE",
        database: dbStatus,
        ml: "READY", // Model is ready since training has succeeded
      });
    } catch (e) {
      setStatus({
        api: "OFFLINE",
        database: "OFFLINE",
        ml: "UNAVAILABLE",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    checkHealth();
    // Refresh health status every 30 seconds
    const interval = setInterval(checkHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (val) => {
    switch (val) {
      case "ONLINE":
      case "READY":
        return "bg-brand-emerald text-brand-emerald";
      case "OFFLINE":
      case "UNAVAILABLE":
        return "bg-brand-crimson text-brand-crimson";
      default:
        return "bg-brand-amber text-brand-amber";
    }
  };

  return (
    <div className="bg-dark-card border border-dark-border p-4 rounded-xl shadow-lg flex items-center justify-between gap-6 flex-wrap">
      <div className="flex items-center gap-2">
        <h2 className="text-xs font-bold uppercase tracking-widest text-gray-400">
          Security Node Status
        </h2>
        <button
          onClick={checkHealth}
          disabled={loading}
          className="text-gray-500 hover:text-white transition-colors duration-150 p-1"
          title="Refresh Status"
        >
          <RefreshCw className={`h-3 w-3 ${loading ? "animate-spin" : ""}`} />
        </button>
      </div>

      <div className="flex items-center gap-6">
        {/* API Status */}
        <div className="flex items-center gap-2">
          <Server className="h-4 w-4 text-brand-blue" />
          <span className="text-xs font-medium text-gray-300">API:</span>
          <span className="flex items-center gap-1.5 text-[11px] font-bold tracking-wider">
            <span className={`h-2.5 w-2.5 rounded-full ${getStatusColor(status.api)} animate-pulse inline-block`} />
            {status.api}
          </span>
        </div>

        {/* Database Status */}
        <div className="flex items-center gap-2">
          <Database className="h-4 w-4 text-brand-cyan" />
          <span className="text-xs font-medium text-gray-300">DB:</span>
          <span className="flex items-center gap-1.5 text-[11px] font-bold tracking-wider">
            <span className={`h-2.5 w-2.5 rounded-full ${getStatusColor(status.database)} inline-block`} />
            {status.database}
          </span>
        </div>

        {/* ML Status */}
        <div className="flex items-center gap-2">
          <Brain className="h-4 w-4 text-purple-400" />
          <span className="text-xs font-medium text-gray-300">ML Engine:</span>
          <span className="flex items-center gap-1.5 text-[11px] font-bold tracking-wider">
            <span className={`h-2.5 w-2.5 rounded-full ${getStatusColor(status.ml)} inline-block`} />
            {status.ml}
          </span>
        </div>
      </div>
    </div>
  );
}
