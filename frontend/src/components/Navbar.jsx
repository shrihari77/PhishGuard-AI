import React from "react";
import { Link, useLocation } from "react-router-dom";
import { Shield, History, Layers, BarChart2 } from "lucide-react";

export default function Navbar() {
  const location = useLocation();

  const navItems = [
    { name: "Dashboard", path: "/", icon: Shield },
    { name: "Scan History", path: "/history", icon: History },
    { name: "Reference Brands", path: "/brands", icon: Layers },
  ];

  return (
    <nav className="bg-dark-card border-b border-dark-border px-6 py-4 sticky top-0 z-50 shadow-lg">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
        {/* Brand/Logo */}
        <Link to="/" className="flex items-center gap-3 group">
          <div className="bg-brand-blue/10 p-2 rounded-lg border border-brand-blue/30 group-hover:border-brand-cyan/50 transition-all duration-300">
            <Shield className="h-6 w-6 text-brand-cyan animate-pulse" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-wider text-white font-outfit">
              PHISHGUARD <span className="text-brand-cyan font-light">AI</span>
            </h1>
            <p className="text-[10px] text-gray-400 tracking-wider">
              EXPLAINABLE PHISHING DETECTION PLATFORM
            </p>
          </div>
        </Link>

        {/* Navigation Items */}
        <div className="flex items-center gap-2">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 border ${
                  isActive
                    ? "bg-brand-blue/10 text-brand-cyan border-brand-blue/30"
                    : "text-gray-400 border-transparent hover:text-white hover:bg-dark-accent/30"
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.name}
              </Link>
            );
          })}
        </div>
      </div>
    </nav>
  );
}
