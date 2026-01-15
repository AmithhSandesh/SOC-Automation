import { useQuery } from "@tanstack/react-query";
import { alertsAPI } from "../lib/api";
import {
  formatDate,
  getSeverityColor,
  getStatusColor,
  truncate,
} from "../lib/utils";
import { FiSearch, FiDownload, FiEye } from "react-icons/fi";
import { useState } from "react";
import { Link } from "react-router-dom";

export default function Alerts() {
  const [search, setSearch] = useState("");
  const [severity, setSeverity] = useState("");
  const [status, setStatus] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["alerts", search, severity, status],
    queryFn: () =>
      alertsAPI.getAlerts({
        search,
        severity,
        status,
        limit: 50,
      }),
    refetchInterval: 15000,
  });

  const alerts = data?.data?.alerts || [];

  const handleExport = () => {
    const csv = [
      ["ID", "Severity", "Description", "Status", "Timestamp"].join(","),
      ...alerts.map((alert: any) =>
        [
          alert.id,
          alert.severity,
          alert.description,
          alert.status,
          alert.timestamp,
        ].join(",")
      ),
    ].join("\n");

    const blob = new Blob([csv], { type: "text/csv" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `alerts-${new Date().toISOString()}.csv`;
    link.click();
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Security Alerts</h2>
          <p className="text-gray-600 mt-1">
            Monitor and manage security alerts
          </p>
        </div>
        <button
          onClick={handleExport}
          className="btn btn-secondary flex items-center space-x-2"
        >
          <FiDownload />
          <span>Export CSV</span>
        </button>
      </div>

      {/* Filters */}
      <div className="card">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="md:col-span-2">
            <div className="relative">
              <FiSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
              <input
                type="text"
                placeholder="Search alerts..."
                className="input pl-10"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
          </div>
          <div>
            <select
              className="input"
              value={severity}
              onChange={(e) => setSeverity(e.target.value)}
            >
              <option value="">All Severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </div>
          <div>
            <select
              className="input"
              value={status}
              onChange={(e) => setStatus(e.target.value)}
            >
              <option value="">All Statuses</option>
              <option value="open">Open</option>
              <option value="investigating">Investigating</option>
              <option value="resolved">Resolved</option>
              <option value="false_positive">False Positive</option>
            </select>
          </div>
        </div>
      </div>

      {/* Alerts Table */}
      <div className="card">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Severity
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Description
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Source
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Status
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Timestamp
                  </th>
                  <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {alerts.map((alert: any) => (
                  <tr key={alert.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3">
                      <span
                        className={`badge ${getSeverityColor(alert.severity)}`}
                      >
                        {alert.severity}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-900">
                      {truncate(alert.description, 80)}
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {alert.source || "SIEM"}
                    </td>
                    <td className="px-4 py-3">
                      <span className={`badge ${getStatusColor(alert.status)}`}>
                        {alert.status}
                      </span>
                    </td>
                    <td className="px-4 py-3 text-sm text-gray-600">
                      {formatDate(alert.timestamp)}
                    </td>
                    <td className="px-4 py-3">
                      <Link
                        to={`/alerts/${alert.id}`}
                        className="text-primary-600 hover:text-primary-700"
                      >
                        <FiEye className="h-5 w-5" />
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {alerts.length === 0 && (
              <div className="text-center py-12 text-gray-500">
                No alerts found
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
