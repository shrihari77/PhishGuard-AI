import React from "react";
import { Globe, Calendar, Clock, Lock } from "lucide-react";

export default function DomainInfo({ data }) {
  const intel = data.domain_intelligence || {};

  if (!intel.available) {
    return (
      <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
        <div className="flex items-center gap-2 border-b border-dark-border pb-3">
          <Globe className="h-5 w-5 text-brand-blue" />
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Domain Intelligence
          </h3>
        </div>
        <p className="text-xs text-gray-500 italic">
          Registry details are unavailable for this domain.
        </p>
      </div>
    );
  }

  // Format date helper
  const formatDate = (dateStr) => {
    if (!dateStr) return "N/A";
    try {
      return new Date(dateStr).toLocaleDateString(undefined, {
        year: "numeric",
        month: "short",
        day: "numeric",
      });
    } catch (e) {
      return dateStr;
    }
  };

  return (
    <div className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl space-y-4">
      <div className="flex items-center gap-2 border-b border-dark-border pb-3">
        <Globe className="h-5 w-5 text-brand-blue" />
        <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
          Domain Intelligence
        </h3>
      </div>

      <div className="grid grid-cols-2 gap-4 text-xs">
        {/* Domain Age */}
        <div className="p-3 bg-dark-bg border border-dark-border rounded-lg flex items-center gap-3">
          <Clock className="h-5 w-5 text-brand-cyan shrink-0" />
          <div>
            <p className="text-gray-500 font-bold uppercase text-[9px] tracking-wider">Domain Age</p>
            <p className="font-semibold text-white mt-0.5">
              {intel.age_days !== undefined ? `${intel.age_days} Days` : "Unknown"}
            </p>
          </div>
        </div>

        {/* Registrar */}
        <div className="p-3 bg-dark-bg border border-dark-border rounded-lg flex items-center gap-3">
          <Lock className="h-5 w-5 text-brand-blue shrink-0" />
          <div>
            <p className="text-gray-500 font-bold uppercase text-[9px] tracking-wider">Registrar</p>
            <p className="font-semibold text-white mt-0.5 truncate max-w-[140px]" title={intel.registrar}>
              {intel.registrar || "Unknown"}
            </p>
          </div>
        </div>

        {/* Creation Date */}
        <div className="p-3 bg-dark-bg border border-dark-border rounded-lg flex items-center gap-3 col-span-2 md:col-span-1">
          <Calendar className="h-5 w-5 text-brand-emerald shrink-0" />
          <div>
            <p className="text-gray-500 font-bold uppercase text-[9px] tracking-wider">Created On</p>
            <p className="font-semibold text-white mt-0.5">
              {formatDate(intel.creation_date)}
            </p>
          </div>
        </div>

        {/* Expiry Date */}
        <div className="p-3 bg-dark-bg border border-dark-border rounded-lg flex items-center gap-3 col-span-2 md:col-span-1">
          <Calendar className="h-5 w-5 text-brand-amber shrink-0" />
          <div>
            <p className="text-gray-500 font-bold uppercase text-[9px] tracking-wider">Expires On</p>
            <p className="font-semibold text-white mt-0.5">
              {formatDate(intel.expiration_date)}
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
