import React from "react";
import Navbar from "./Navbar";
import SystemStatus from "./SystemStatus";

export default function Layout({ children }) {
  return (
    <div className="min-h-screen bg-dark-bg text-gray-200 flex flex-col selection:bg-brand-cyan selection:text-dark-bg font-sans">
      <Navbar />
      
      {/* Sub-Header Node Status Banner */}
      <div className="max-w-7xl w-full mx-auto px-6 mt-6">
        <SystemStatus />
      </div>

      <main className="flex-1 max-w-7xl w-full mx-auto px-6 py-8">
        {children}
      </main>

      <footer className="border-t border-dark-border py-6 bg-dark-card mt-12">
        <div className="max-w-7xl mx-auto px-6 flex flex-col md:flex-row items-center justify-between gap-4 text-xs text-gray-500">
          <div>
            <p className="font-semibold text-gray-400">PHISHGUARD AI — SIH 2026 Demonstration Node</p>
            <p>Explainable AI-Powered Phishing Domain Detection (ID: SIH1454)</p>
          </div>
          <div className="text-right">
            <p>Version 0.1.0 (Phase 5 MVP)</p>
            <p className="text-[10px] text-gray-600">Secure Sandboxed Analysis Active</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
