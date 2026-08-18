import React, { useEffect, useState } from "react";
import { Terminal, Shield, RefreshCw } from "lucide-react";

const STAGES = [
  "[1] URL validation",
  "[2] SSRF security check",
  "[3] DNS/RDAP analysis",
  "[4] SSL inspection",
  "[5] Browser rendering",
  "[6] DOM analysis",
  "[7] Brand detection",
  "[8] Visual similarity",
  "[9] ML prediction",
  "[10] Final risk calculation"
];

export default function LoadingScanner() {
  const [currentStage, setCurrentStage] = useState(0);
  const [consoleLog, setConsoleLog] = useState([]);

  useEffect(() => {
    // Add first stage log entry immediately
    setConsoleLog([`[VALIDATE] ${STAGES[0]}`]);

    const interval = setInterval(() => {
      setCurrentStage((prev) => {
        const next = prev + 1;
        if (next < STAGES.length) {
          const logPrefix = getLogPrefix(next);
          setConsoleLog((logs) => [...logs, `${logPrefix} ${STAGES[next]}`]);
          return next;
        } else {
          clearInterval(interval);
          return prev;
        }
      });
    }, 600);

    return () => clearInterval(interval);
  }, []);

  const getLogPrefix = (index) => {
    switch (index) {
      case 1: return "[SSRF]";
      case 2: return "[DNS/RDAP]";
      case 3: return "[SSL]";
      case 4: return "[RENDER]";
      case 5: return "[DOM]";
      case 6: return "[BRAND]";
      case 7: return "[SIMILARITY]";
      case 8: return "[ML]";
      case 9: return "[RISK]";
      default: return "[INFO]";
    }
  };


  return (
    <div className="bg-black border border-dark-border p-6 rounded-2xl shadow-2xl font-mono text-xs text-green-400 max-w-2xl mx-auto space-y-6">
      <div className="flex items-center justify-between border-b border-dark-border pb-3 text-gray-400">
        <div className="flex items-center gap-2">
          <Terminal className="h-4 w-4 text-brand-cyan" />
          <span>PHISHGUARD AICORE DETECTOR v0.1.0</span>
        </div>
        <div className="flex items-center gap-1.5 animate-pulse text-brand-cyan">
          <RefreshCw className="h-3 w-3 animate-spin" />
          <span className="text-[10px]">SCAN ACTIVE</span>
        </div>
      </div>

      {/* Terminal log feed */}
      <div className="space-y-2 max-h-64 overflow-y-auto">
        {consoleLog.map((log, index) => (
          <div key={index} className="animate-fadeIn">
            <span className="text-gray-500">[{new Date().toLocaleTimeString()}]</span>{" "}
            <span className={log.includes("[INIT]") ? "text-blue-400" : log.includes("[ML]") ? "text-purple-400" : "text-green-400"}>
              {log}
            </span>
          </div>
        ))}
        {currentStage < STAGES.length - 1 && (
          <div className="text-gray-500 animate-pulse">_</div>
        )}
      </div>

      {/* Progressive visual tracker */}
      <div className="border-t border-dark-border pt-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-[10px] text-gray-500">PIPELINE EXECUTION STATE</span>
          <span className="text-[10px] text-brand-cyan font-bold">
            {Math.round(((currentStage + 1) / STAGES.length) * 100)}% COMPLETE
          </span>
        </div>
        <div className="w-full bg-dark-bg h-1.5 rounded-full overflow-hidden border border-dark-border">
          <div
            className="bg-brand-cyan h-full rounded-full transition-all duration-300 shadow-[0_0_8px_#00F0FF]"
            style={{ width: `${((currentStage + 1) / STAGES.length) * 100}%` }}
          />
        </div>
      </div>
    </div>
  );
}
