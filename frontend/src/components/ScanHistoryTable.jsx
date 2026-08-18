import React, { useState } from "react";
import { Link } from "react-router-dom";
import { Search, Eye, Filter, RefreshCcw } from "lucide-react";
import RiskBadge from "./RiskBadge";

export default function ScanHistoryTable({ history, onRefresh }) {
  const [searchTerm, setSearchTerm] = useState("");
  const [riskFilter, setRiskFilter] = useState("ALL");

  // Filter scan history
  const filteredHistory = history.filter((item) => {
    // Search filter
    const matchesSearch =
      item.url?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.domain?.toLowerCase().includes(searchTerm.toLowerCase());

    // Risk level filter logic
    if (riskFilter === "ALL") return matchesSearch;
    
    const score = item.risk_score || 0;
    let level = "SAFE";
    if (score > 74) level = "CRITICAL";
    else if (score > 49) level = "HIGH";
    else if (score > 24) level = "SUSPICIOUS";

    return matchesSearch && level === riskFilter;
  });

  const formatDate = (dateStr) => {
    if (!dateStr) return "—";
    try {
      return new Date(dateStr).toLocaleString(undefined, {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
      });
    } catch (e) {
      return dateStr;
    }
  };

  return (
    <div className="bg-dark-card border border-dark-border rounded-2xl shadow-xl overflow-hidden">
      {/* Table Headers / Filters */}
      <div className="p-6 border-b border-dark-border flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-lg font-bold text-white font-outfit">Historical Scan Registry</h2>
          <p className="text-xs text-gray-400">Review and query details of previous domain intelligence runs.</p>
        </div>
        <button
          onClick={onRefresh}
          className="self-end sm:self-center flex items-center gap-1 text-[11px] font-bold text-brand-blue hover:text-brand-cyan transition-colors"
        >
          <RefreshCcw className="h-3.5 w-3.5" />
          REFRESH HISTORY
        </button>
      </div>

      <div className="p-6 bg-dark-bg/30 border-b border-dark-border flex flex-col sm:flex-row gap-4 items-center">
        {/* Search */}
        <div className="relative flex-1 w-full">
          <span className="absolute left-3 top-2.5 text-gray-500">
            <Search className="h-4 w-4" />
          </span>
          <input
            type="text"
            placeholder="Search by URL or domain..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-dark-bg border border-dark-border rounded-lg pl-9 pr-4 py-2 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-brand-blue"
          />
        </div>

        {/* Filter */}
        <div className="flex items-center gap-2 w-full sm:w-auto">
          <Filter className="h-4 w-4 text-gray-500" />
          <select
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
            className="bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-xs text-white focus:outline-none focus:border-brand-blue w-full sm:w-auto"
          >
            <option value="ALL">All Threat Levels</option>
            <option value="SAFE">Safe (0-24)</option>
            <option value="SUSPICIOUS">Suspicious (25-49)</option>
            <option value="HIGH">High Risk (50-74)</option>
            <option value="CRITICAL">Critical (75-100)</option>
          </select>
        </div>
      </div>

      {/* History Grid/Table */}
      <div className="overflow-x-auto">
        {filteredHistory.length === 0 ? (
          <div className="p-12 text-center text-gray-500 text-xs">
            No historical scans found matching current filters.
          </div>
        ) : (
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-dark-border text-gray-500 font-bold uppercase tracking-wider bg-dark-bg/20">
                <th className="py-4 px-6">Scan Date</th>
                <th className="py-4 px-6">Domain</th>
                <th className="py-4 px-6">Risk Score</th>
                <th className="py-4 px-6">Risk Level</th>
                <th className="py-4 px-6">ML Prob.</th>
                <th className="py-4 px-6">Status</th>
                <th className="py-4 px-6 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-dark-border/40">
              {filteredHistory.map((item) => (
                <tr key={item.id} className="hover:bg-dark-accent/10 transition-colors">
                  <td className="py-4 px-6 text-gray-400 whitespace-nowrap">
                    {formatDate(item.created_at)}
                  </td>
                  <td className="py-4 px-6 font-semibold text-white truncate max-w-[200px]" title={item.url}>
                    {item.domain}
                  </td>
                  <td className="py-4 px-6 font-mono font-bold text-gray-200">
                    {item.risk_score !== null ? `${item.risk_score}/100` : "—"}
                  </td>
                  <td className="py-4 px-6">
                    {item.risk_score !== null ? (
                      <RiskBadge score={item.risk_score} />
                    ) : (
                      "—"
                    )}
                  </td>
                  <td className="py-4 px-6 font-mono text-gray-400">
                    {item.ml_probability !== null
                      ? `${Math.round(item.ml_probability * 100)}%`
                      : "—"}
                  </td>
                  <td className="py-4 px-6">
                    <span
                      className={`px-1.5 py-0.5 rounded text-[10px] font-bold ${
                        item.status === "COMPLETED"
                          ? "bg-brand-emerald/10 text-brand-emerald"
                          : item.status === "FAILED"
                          ? "bg-brand-crimson/10 text-brand-crimson"
                          : "bg-brand-amber/10 text-brand-amber"
                      }`}
                    >
                      {item.status}
                    </span>
                  </td>
                  <td className="py-4 px-6 text-right">
                    <Link
                      to={`/scan/${item.id}`}
                      className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-dark-bg hover:bg-dark-accent/40 border border-dark-border text-brand-blue hover:text-brand-cyan font-bold rounded transition-colors"
                    >
                      <Eye className="h-3.5 w-3.5" />
                      VIEW REPORT
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  );
}
