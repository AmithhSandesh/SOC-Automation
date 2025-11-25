import { Outlet, Link, useLocation, useNavigate } from "react-router-dom";
import { useAuthStore } from "../store/authStore";
import { wsService } from "../lib/websocket";
import { useEffect } from "react";
import {
  FiHome,
  FiAlertTriangle,
  FiShield,
  FiCpu,
  FiActivity,
  FiGrid,
  FiBriefcase,
  FiSettings,
  FiLogOut,
  FiMenu,
} from "react-icons/fi";
import { useState } from "react";

export default function Layout() {
  const location = useLocation();
  const navigate = useNavigate();
  const { user, logout, token } = useAuthStore();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  useEffect(() => {
    if (token) {
      wsService.connect(token);
    }
    return () => {
      wsService.disconnect();
    };
  }, [token]);

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  const navigation = [
    { name: "Dashboard", href: "/", icon: FiHome },
    { name: "Alerts", href: "/alerts", icon: FiAlertTriangle },
    { name: "Threat Intel", href: "/threat-intel", icon: FiShield },
    { name: "Playbooks", href: "/playbooks", icon: FiGrid },
    { name: "Correlation", href: "/correlation", icon: FiActivity },
    { name: "Machine Learning", href: "/ml", icon: FiCpu },
    { name: "Cases", href: "/cases", icon: FiBriefcase },
    { name: "Settings", href: "/settings", icon: FiSettings },
  ];

  return (
    <div className="min-h-screen flex bg-gray-50">
      {/* Sidebar */}
      <div
        className={`${
          sidebarOpen ? "w-64" : "w-20"
        } bg-gray-900 text-white transition-all duration-300 flex flex-col`}
      >
        {/* Logo */}
        <div className="h-16 flex items-center justify-between px-4 border-b border-gray-800">
          {sidebarOpen && (
            <div className="flex items-center space-x-2">
              <FiShield className="h-8 w-8 text-primary-400" />
              <span className="font-bold text-lg">SOC Platform</span>
            </div>
          )}
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 rounded-lg hover:bg-gray-800"
          >
            <FiMenu className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-2 py-4 space-y-1">
          {navigation.map((item) => {
            const isActive = location.pathname === item.href;
            return (
              <Link
                key={item.name}
                to={item.href}
                className={`flex items-center px-3 py-3 rounded-lg transition-colors ${
                  isActive
                    ? "bg-primary-600 text-white"
                    : "text-gray-300 hover:bg-gray-800 hover:text-white"
                } ${!sidebarOpen && "justify-center"}`}
              >
                <item.icon className={`h-5 w-5 ${sidebarOpen && "mr-3"}`} />
                {sidebarOpen && (
                  <span className="font-medium">{item.name}</span>
                )}
              </Link>
            );
          })}
        </nav>

        {/* User section */}
        <div className="border-t border-gray-800 p-4">
          {sidebarOpen && (
            <div className="mb-3">
              <p className="text-sm font-medium truncate">{user?.username}</p>
              <p className="text-xs text-gray-400 truncate">{user?.email}</p>
            </div>
          )}
          <button
            onClick={handleLogout}
            className={`flex items-center w-full px-3 py-2 text-gray-300 rounded-lg hover:bg-gray-800 hover:text-white transition-colors ${
              !sidebarOpen && "justify-center"
            }`}
          >
            <FiLogOut className={`h-5 w-5 ${sidebarOpen && "mr-3"}`} />
            {sidebarOpen && <span>Logout</span>}
          </button>
        </div>
      </div>

      {/* Main content */}
      <div className="flex-1 flex flex-col overflow-hidden">
        {/* Header */}
        <header className="bg-white shadow-sm h-16 flex items-center justify-between px-6">
          <h1 className="text-2xl font-bold text-gray-900">
            {navigation.find((item) => item.href === location.pathname)?.name ||
              "SOC Automation"}
          </h1>
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              <div className="h-2 w-2 bg-success-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-gray-600">System Online</span>
            </div>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 overflow-y-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
