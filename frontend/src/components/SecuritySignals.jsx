import React from "react";
import { CheckCircle, AlertTriangle, XCircle, MinusCircle } from "lucide-react";

export default function SecuritySignals({ data }) {
  const getUrlStatus = () => {
    const feats = data.url_features || {};
    if (feats.is_ip_address?.value || feats.suspicious_keywords?.value) {
      return { label: "Warning", style: "text-brand-amber", icon: AlertTriangle };
    }
    return { label: "Safe", style: "text-brand-emerald", icon: CheckCircle };
  };

  const getDomainStatus = () => {
    const intel = data.domain_intelligence || {};
    if (!intel.available) {
      return { label: "Unavailable", style: "text-gray-500", icon: MinusCircle };
    }
    if (intel.age_days !== undefined && intel.age_days < 30) {
      return { label: "Dangerous", style: "text-brand-crimson", icon: XCircle };
    }
    return { label: "Safe", style: "text-brand-emerald", icon: CheckCircle };
  };

  const getDnsStatus = () => {
    const dns = data.dns_information || {};
    if (!dns.A || dns.A.length === 0) {
      return { label: "Unavailable", style: "text-gray-500", icon: MinusCircle };
    }
    return { label: "Safe", style: "text-brand-emerald", icon: CheckCircle };
  };

  const getSslStatus = () => {
    const ssl = data.https_information || {};
    if (!ssl.https_enabled) {
      return { label: "Dangerous", style: "text-brand-crimson", icon: XCircle };
    }
    if (!ssl.certificate_valid) {
      return { label: "Dangerous", style: "text-brand-crimson", icon: XCircle };
    }
    return { label: "Safe", style: "text-brand-emerald", icon: CheckCircle };
  };

  const getWebpageStatus = () => {
    const page = data.page_analysis || {};
    const acq_ok = data.screenshot?.available || false;
    const redirects = data.warnings?.some(w => w.feature === "cross_domain_redirect") || false;
    
    if (!acq_ok) {
      return { label: "Unavailable", style: "text-gray-500", icon: MinusCircle };
    }
    if (redirects) {
      return { label: "Warning", style: "text-brand-amber", icon: AlertTriangle };
    }
    return { label: "Safe", style: "text-brand-emerald", icon: CheckCircle };
  };

  const getMlStatus = () => {
    const ml = data.ml_prediction || {};
    if (!ml.available) {
      return { label: "Unavailable", style: "text-gray-500", icon: MinusCircle };
    }
    if (ml.prediction === 1) {
      return { label: "Dangerous", style: "text-brand-crimson", icon: XCircle };
    }
    return { label: "Safe", style: "text-brand-emerald", icon: CheckCircle };
  };

  const signals = [
    { name: "URL Structure Heuristics", status: getUrlStatus() },
    { name: "Domain Intelligence (WHOIS)", status: getDomainStatus() },
    { name: "DNS Resolution Mapping", status: getDnsStatus() },
    { name: "SSL Certificate Validation", status: getSslStatus() },
    { name: "Webpage DOM Inspection", status: getWebpageStatus() },
    { name: "Machine Learning (Random Forest)", status: getMlStatus() }
  ];

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <h3 className="text-sm font-bold text-gray-400 uppercase tracking-widest">
        Security Signals Matrix
      </h3>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {signals.map((sig, idx) => {
          const StatusIcon = sig.status.icon;
          return (
            <div
              key={idx}
              className="flex items-center justify-between p-3 rounded-lg bg-dark-bg border border-dark-border"
            >
              <span className="text-xs text-gray-300 font-medium">
                {sig.name}
              </span>
              <div className={`flex items-center gap-1.5 text-xs font-bold ${sig.status.style}`}>
                <StatusIcon className="h-4 w-4 shrink-0" />
                <span>{sig.status.label}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
