import React, { useState } from "react";
import { Layers, ShieldCheck, Plus, Trash2, Edit2, AlertCircle } from "lucide-react";

export default function ReferenceBrands() {
  // Set up mock brand state for dashboard SIH display
  const [brands, setBrands] = useState([
    {
      id: "1",
      name: "PayPal",
      domain: "paypal.com",
      created_at: "2026-08-10T12:00:00Z",
    },
    {
      id: "2",
      name: "Google Accounts",
      domain: "accounts.google.com",
      created_at: "2026-08-11T14:30:00Z",
    },
    {
      id: "3",
      name: "Microsoft",
      domain: "microsoft.com",
      created_at: "2026-08-12T09:15:00Z",
    },
    {
      id: "4",
      name: "Amazon Login",
      domain: "amazon.com",
      created_at: "2026-08-14T10:00:00Z",
    },
    {
      id: "5",
      name: "Chase Bank",
      domain: "chase.com",
      created_at: "2026-08-15T16:45:00Z",
    }
  ]);

  const [newBrandName, setNewBrandName] = useState("");
  const [newBrandDomain, setNewBrandDomain] = useState("");
  const [showAddForm, setShowAddForm] = useState(false);
  const [error, setError] = useState("");

  const handleAddBrand = (e) => {
    e.preventDefault();
    setError("");

    const name = newBrandName.trim();
    const domain = newBrandDomain.trim();

    if (!name || !domain) {
      setError("Please fill in both name and domain fields.");
      return;
    }

    // Check if domain is already in the list
    if (brands.some(b => b.domain.toLowerCase() === domain.toLowerCase())) {
      setError("This brand domain is already registered as a reference.");
      return;
    }

    const newBrand = {
      id: String(brands.length + 1),
      name,
      domain,
      created_at: new Date().toISOString(),
    };

    setBrands([...brands, newBrand]);
    setNewBrandName("");
    setNewBrandDomain("");
    setShowAddForm(false);
  };

  const handleDeleteBrand = (id) => {
    setBrands(brands.filter(b => b.id !== id));
  };

  return (
    <div className="space-y-6 animate-fadeIn">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="text-2xl font-black text-white font-outfit uppercase tracking-wider">
            Reference Brands Catalog
          </h2>
          <p className="text-sm text-gray-400">
            Registered legitimate brand domains used for visual SSIM lookup comparison.
          </p>
        </div>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="self-start sm:self-center flex items-center gap-1.5 px-4 py-2.5 bg-brand-blue hover:bg-blue-600 active:bg-blue-700 text-white font-bold rounded-lg text-xs tracking-wider transition-all"
        >
          <Plus className="h-4 w-4" />
          ADD REFERENCE BRAND
        </button>
      </div>

      {/* Add Brand Form */}
      {showAddForm && (
        <form
          onSubmit={handleAddBrand}
          className="bg-dark-card border border-dark-border p-6 rounded-2xl shadow-xl max-w-lg space-y-4 animate-fadeIn"
        >
          <h3 className="text-sm font-bold text-white uppercase tracking-wider font-outfit">
            Register Reference Target
          </h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-[10px] text-gray-400 font-bold uppercase tracking-wider mb-1.5">
                Brand Name
              </label>
              <input
                type="text"
                value={newBrandName}
                onChange={(e) => setNewBrandName(e.target.value)}
                placeholder="e.g. PayPal"
                className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-xs text-white placeholder-gray-600 focus:outline-none focus:border-brand-blue"
              />
            </div>
            <div>
              <label className="block text-[10px] text-gray-400 font-bold uppercase tracking-wider mb-1.5">
                Brand Domain
              </label>
              <input
                type="text"
                value={newBrandDomain}
                onChange={(e) => setNewBrandDomain(e.target.value)}
                placeholder="e.g. paypal.com"
                className="w-full bg-dark-bg border border-dark-border rounded-lg px-3 py-2 text-xs text-white placeholder-gray-600 focus:outline-none focus:border-brand-blue"
              />
            </div>
          </div>

          {error && (
            <p className="text-[11px] text-brand-crimson bg-brand-crimson/5 border border-brand-crimson/10 p-2 rounded">
              {error}
            </p>
          )}

          <div className="flex gap-2">
            <button
              type="submit"
              className="px-4 py-2 bg-brand-blue hover:bg-blue-600 text-white font-bold rounded text-xs tracking-wider transition-colors"
            >
              SAVE REFERENCE
            </button>
            <button
              type="button"
              onClick={() => {
                setShowAddForm(false);
                setError("");
              }}
              className="px-4 py-2 bg-dark-bg hover:bg-dark-accent/40 border border-dark-border text-gray-400 hover:text-white font-bold rounded text-xs tracking-wider transition-colors"
            >
              CANCEL
            </button>
          </div>
        </form>
      )}

      {/* Warning Alert */}
      <div className="p-4 bg-brand-blue/5 border border-brand-blue/20 rounded-xl text-xs text-brand-cyan flex items-start gap-2.5">
        <AlertCircle className="h-4 w-4 shrink-0 mt-0.5" />
        <div>
          <p className="font-bold uppercase tracking-wide text-[10px]">SIH Demonstration Environment</p>
          <p className="text-gray-400 mt-0.5">
            The frontend is prepared for Add/Edit/Delete actions. Operations are running inside the local react state sandbox. Backend SSIM comparison routines will link dynamically in Phase 6.
          </p>
        </div>
      </div>

      {/* Brands Table */}
      <div className="bg-dark-card border border-dark-border rounded-2xl shadow-xl overflow-hidden">
        <table className="w-full text-left text-xs border-collapse">
          <thead>
            <tr className="border-b border-dark-border text-gray-500 font-bold uppercase tracking-wider bg-dark-bg/20">
              <th className="py-4 px-6">Brand Target</th>
              <th className="py-4 px-6">Verified Domain</th>
              <th className="py-4 px-6">Verification Date</th>
              <th className="py-4 px-6">Matching Mode</th>
              <th className="py-4 px-6 text-right">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-dark-border/40 text-gray-300">
            {brands.map((brand) => (
              <tr key={brand.id} className="hover:bg-dark-accent/5 transition-colors">
                <td className="py-4 px-6 font-bold text-white flex items-center gap-2">
                  <div className="bg-brand-emerald/10 p-1 rounded border border-brand-emerald/20 text-brand-emerald">
                    <ShieldCheck className="h-3.5 w-3.5" />
                  </div>
                  {brand.name}
                </td>
                <td className="py-4 px-6 font-mono text-brand-cyan">{brand.domain}</td>
                <td className="py-4 px-6 text-gray-400">
                  {new Date(brand.created_at).toLocaleDateString()}
                </td>
                <td className="py-4 px-6">
                  <span className="px-1.5 py-0.5 bg-dark-bg border border-dark-border text-[9px] font-bold text-gray-500 rounded tracking-wider">
                    SSIM / DOM
                  </span>
                </td>
                <td className="py-4 px-6 text-right space-x-1.5">
                  <button
                    disabled
                    title="Edit (Requires backend API)"
                    className="inline-flex p-1.5 bg-dark-bg border border-dark-border text-gray-600 rounded cursor-not-allowed"
                  >
                    <Edit2 className="h-3.5 w-3.5" />
                  </button>
                  <button
                    onClick={() => handleDeleteBrand(brand.id)}
                    title="Delete Brand"
                    className="inline-flex p-1.5 bg-dark-bg hover:bg-brand-crimson/10 border border-dark-border hover:border-brand-crimson/30 text-gray-500 hover:text-brand-crimson rounded transition-colors"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
