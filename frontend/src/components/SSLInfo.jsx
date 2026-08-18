import React from "react";
import { Lock, ShieldCheck, ShieldAlert, Calendar } from "lucide-react";

export default function SSLInfo({ data }) {
  const ssl = data.https_information || {};

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center gap-2 border-b border-dark-border pb-3">
        <Lock className="h-5 w-5 text-brand-blue" />
        <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
          SSL/TLS Certificate details
        </h3>
      </div>

      <div className="space-y-4">
        {/* Certificate Validity Header */}
        <div className="flex items-center gap-3 p-3 rounded-lg bg-dark-bg border border-dark-border">
          {ssl.certificate_valid ? (
            <>
              <ShieldCheck className="h-6 w-6 text-brand-emerald shrink-0" />
              <div className="text-xs">
                <p className="font-bold text-brand-emerald">SECURE CERTIFICATE ACTIVE</p>
                <p className="text-gray-400 mt-0.5">SSL handshake established successfully.</p>
              </div>
            </>
          ) : (
            <>
              <ShieldAlert className="h-6 w-6 text-brand-crimson shrink-0" />
              <div className="text-xs">
                <p className="font-bold text-brand-crimson">INSECURE CONNECTION WARNING</p>
                <p className="text-gray-400 mt-0.5">
                  {ssl.error || "No valid SSL/TLS certificate detected."}
                </p>
              </div>
            </>
          )}
        </div>

        {/* Certificate Details list */}
        {ssl.certificate_available && (
          <div className="grid grid-cols-2 gap-3 text-[11px] text-gray-400">
            {/* Common Name */}
            <div className="bg-dark-bg/60 p-2.5 rounded border border-dark-border col-span-2">
              <span className="text-[9px] text-gray-500 font-bold block mb-0.5 uppercase">Subject Common Name</span>
              <span className="font-mono text-gray-200 text-xs truncate block">{ssl.subject_cn || "N/A"}</span>
            </div>

            {/* Issuer */}
            <div className="bg-dark-bg/60 p-2.5 rounded border border-dark-border col-span-2 md:col-span-1">
              <span className="text-[9px] text-gray-500 font-bold block mb-0.5 uppercase">Certificate Issuer</span>
              <span className="text-gray-200 text-xs font-semibold truncate block" title={ssl.issuer}>{ssl.issuer || "N/A"}</span>
            </div>

            {/* Expiry */}
            <div className="bg-dark-bg/60 p-2.5 rounded border border-dark-border col-span-2 md:col-span-1 flex items-center gap-2">
              <Calendar className="h-4 w-4 text-brand-amber shrink-0" />
              <div>
                <span className="text-[9px] text-gray-500 font-bold block uppercase">Expiry Date</span>
                <span className="text-gray-200 text-[10px] font-semibold block">{ssl.expiry_date || "N/A"}</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
