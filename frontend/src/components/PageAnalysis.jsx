import React from "react";
import { FileText, LayoutGrid, Code, FileCheck, Layers, ExternalLink } from "lucide-react";

export default function PageAnalysis({ data }) {
  const page = data.page_analysis || {};

  if (!page || Object.keys(page).length === 0) {
    return (
      <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
        <div className="flex items-center gap-2 border-b border-dark-border pb-3">
          <FileText className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Webpage DOM Analysis
          </h3>
        </div>
        <p className="text-xs text-gray-500 italic">DOM statistics unavailable for this URL.</p>
      </div>
    );
  }

  // Define metrics grid configuration
  const metrics = [
    { name: "DOM Nodes", val: page.dom_elements, icon: LayoutGrid, color: "text-blue-400" },
    { name: "Forms", val: page.forms, icon: FileCheck, color: "text-brand-cyan" },
    { name: "Input Fields", val: page.inputs, icon: FileText, color: "text-brand-amber" },
    { name: "Internal Links", val: page.links, icon: Layers, color: "text-brand-emerald" },
    { name: "External Links", val: page.external_links, icon: ExternalLink, color: "text-orange-400" },
    { name: "Scripts", val: page.scripts, icon: Code, color: "text-purple-400" },
  ];

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-dark-border pb-3">
        <div className="flex items-center gap-2">
          <FileText className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Webpage DOM Analysis
          </h3>
        </div>
        <span className="text-[10px] text-gray-400 font-medium">
          Size: {page.html_size ? `${(page.html_size / 1024).toFixed(1)} KB` : "Unknown"}
        </span>
      </div>

      <div className="space-y-3">
        {/* Page Title */}
        <div className="bg-dark-bg p-3 rounded-lg border border-dark-border">
          <span className="text-[9px] text-gray-500 font-bold block uppercase tracking-wider mb-0.5">
            Page Title (Scraped)
          </span>
          <p className="text-xs font-semibold text-white truncate" title={page.title}>
            {page.title || <span className="text-gray-600 italic">No Title Tag Detected</span>}
          </p>
        </div>

        {/* Metrics Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
          {metrics.map((m, idx) => {
            const Icon = m.icon;
            return (
              <div key={idx} className="bg-dark-bg/60 p-3 rounded border border-dark-border flex flex-col justify-center">
                <div className="flex items-center gap-1.5 text-gray-500 mb-1">
                  <Icon className={`h-3.5 w-3.5 ${m.color}`} />
                  <span className="text-[9px] font-bold tracking-wide uppercase">{m.name}</span>
                </div>
                <span className="text-base font-extrabold text-white font-mono">
                  {m.val !== undefined ? m.val : "—"}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
