import { useQuery } from "@tanstack/react-query";
import { alertsAPI, correlationAPI } from "../lib/api";
import { formatRelativeTime, getSeverityColor } from "../lib/utils";
import { FiAlertTriangle, FiShield, FiActivity, FiClock } from "react-icons/fi";
import { Line, Doughnut } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import { Link } from "react-router-dom";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
);

export default function Dashboard() {
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ["statistics"],
    queryFn: () => alertsAPI.getStatistics(),
    refetchInterval: 30000, // Refresh every 30 seconds
  });

  const { data: recentAlerts, isLoading: alertsLoading } = useQuery({
    queryKey: ["recentAlerts"],
    queryFn: () => alertsAPI.getAlerts({ limit: 10 }),
    refetchInterval: 10000, // Refresh every 10 seconds
  });

  const { data: correlationStats } = useQuery({
    queryKey: ["correlationStats"],
    queryFn: () => correlationAPI.getStatistics(),
    refetchInterval: 30000,
  });

  const statisticsData = stats?.data || {};
  const alerts = recentAlerts?.data?.alerts || [];
  const correlationData = correlationStats?.data || {};

  // Stat cards
  const statCards = [
    {
      title: "Total Alerts",
      value: statisticsData.total_alerts || 0,
      icon: FiAlertTriangle,
      color: "primary",
      trend: "+12%",
    },
    {
      title: "Critical Alerts",
      value: statisticsData.critical_alerts || 0,
      icon: FiShield,
      color: "danger",
      trend: "-5%",
    },
    {
      title: "Active Correlations",
      value: correlationData.total_correlations || 0,
      icon: FiActivity,
      color: "warning",
      trend: "+8%",
    },
    {
      title: "Avg Response Time",
      value: "2.3m",
      icon: FiClock,
      color: "success",
      trend: "-15%",
    },
  ];

  // Chart data
  const lineChartData = {
    labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    datasets: [
      {
        label: "Alerts",
        data: [45, 52, 38, 65, 73, 48, 60],
        borderColor: "rgb(14, 165, 233)",
        backgroundColor: "rgba(14, 165, 233, 0.1)",
        tension: 0.4,
      },
    ],
  };

  const doughnutChartData = {
    labels: ["Critical", "High", "Medium", "Low"],
    datasets: [
      {
        data: [
          statisticsData.critical_alerts || 0,
          statisticsData.high_alerts || 0,
          statisticsData.medium_alerts || 0,
          statisticsData.low_alerts || 0,
        ],
        backgroundColor: [
          "rgb(239, 68, 68)",
          "rgb(251, 146, 60)",
          "rgb(250, 204, 21)",
          "rgb(34, 197, 94)",
        ],
      },
    ],
  };

  if (statsLoading || alertsLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {statCards.map((stat) => {
          const Icon = stat.icon;
          return (
            <div key={stat.title} className="card">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-600 mb-1">{stat.title}</p>
                  <p className="text-3xl font-bold text-gray-900">
                    {stat.value}
                  </p>
                  <p
                    className={`text-sm mt-2 ${
                      stat.trend.startsWith("+")
                        ? "text-success-600"
                        : "text-danger-600"
                    }`}
                  >
                    {stat.trend} from last week
                  </p>
                </div>
                <div className={`p-3 rounded-lg bg-${stat.color}-100`}>
                  <Icon className={`h-8 w-8 text-${stat.color}-600`} />
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Alert Trends</h3>
          <Line
            data={lineChartData}
            options={{ responsive: true, maintainAspectRatio: true }}
          />
        </div>
        <div className="card">
          <h3 className="text-lg font-semibold mb-4">Alerts by Severity</h3>
          <div className="flex justify-center">
            <div className="w-64 h-64">
              <Doughnut
                data={doughnutChartData}
                options={{ responsive: true, maintainAspectRatio: true }}
              />
            </div>
          </div>
        </div>
      </div>

      {/* Recent Alerts */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold">Recent Alerts</h3>
          <Link
            to="/alerts"
            className="text-primary-600 hover:text-primary-700 text-sm font-medium"
          >
            View All →
          </Link>
        </div>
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
                  Time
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
                    {alert.title || alert.description}
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {alert.source || "SIEM"}
                  </td>
                  <td className="px-4 py-3">
                    <span className="badge badge-info">{alert.status}</span>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {formatRelativeTime(alert.created_at || alert.timestamp)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {alerts.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No alerts found
            </div>
          )}
        </div>
      </div>

      {/* System Health */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <h4 className="font-medium text-gray-900 mb-2">SIEM Integration</h4>
          <div className="flex items-center">
            <div className="h-3 w-3 bg-success-500 rounded-full mr-2"></div>
            <span className="text-sm text-gray-600">Connected</span>
          </div>
        </div>
        <div className="card">
          <h4 className="font-medium text-gray-900 mb-2">
            Threat Intelligence
          </h4>
          <div className="flex items-center">
            <div className="h-3 w-3 bg-success-500 rounded-full mr-2"></div>
            <span className="text-sm text-gray-600">Active</span>
          </div>
        </div>
        <div className="card">
          <h4 className="font-medium text-gray-900 mb-2">Playbook Engine</h4>
          <div className="flex items-center">
            <div className="h-3 w-3 bg-success-500 rounded-full mr-2"></div>
            <span className="text-sm text-gray-600">Running</span>
          </div>
        </div>
      </div>
    </div>
  );
}
