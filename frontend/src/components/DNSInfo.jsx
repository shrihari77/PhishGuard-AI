import React from "react";
import { Server } from "lucide-react";

export default function DNSInfo({ data }) {
  const dns = data.dns_information || {};

  const recordTypes = [
    { key: "A", name: "A Records (IPv4)" },
    { key: "AAAA", name: "AAAA Records (IPv6)" },
    { key: "MX", name: "MX Records (Mail Exchange)" },
    { key: "NS", name: "NS Records (Name Server)" },
  ];

  const hasRecords = Object.values(dns).some(arr => Array.isArray(arr) && arr.length > 0) || dns.TXT_present;

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center justify-between border-b border-dark-border pb-3">
        <div className="flex items-center gap-2">
          <Server className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            DNS Records Map
          </h3>
        </div>
        {dns.TXT_present && (
          <span className="text-[9px] bg-brand-cyan/10 text-brand-cyan px-2 py-0.5 rounded font-black tracking-wider border border-brand-cyan/20">
            TXT PRESENT
          </span>
        )}
      </div>

      {!hasRecords ? (
        <p className="text-xs text-gray-500 italic">No DNS records found for this domain.</p>
      ) : (
        <div className="space-y-3 max-h-60 overflow-y-auto pr-1">
          {recordTypes.map((type) => {
            const records = dns[type.key] || [];
            return (
              <div key={type.key} className="bg-dark-bg p-3 rounded-lg border border-dark-border space-y-1.5">
                <span className="text-[10px] text-gray-500 font-bold tracking-wider uppercase">
                  {type.name}
                </span>
                {records.length === 0 ? (
                  <p className="text-xs text-gray-500 italic">No records detected</p>
                ) : (
                  <div className="flex flex-wrap gap-1.5">
                    {records.map((rec, idx) => (
                      <span
                        key={idx}
                        className="px-2 py-1 bg-dark-accent/40 border border-dark-border text-gray-300 font-mono text-[10px] rounded"
                      >
                        {rec}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
