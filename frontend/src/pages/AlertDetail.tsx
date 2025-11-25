import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useParams, useNavigate } from "react-router-dom";
import { alertsAPI, threatIntelAPI, playbooksAPI } from "../lib/api";
import { formatDate, getSeverityColor, getStatusColor } from "../lib/utils";
import { FiArrowLeft, FiShield, FiPlay, FiCheck, FiX } from "react-icons/fi";
import toast from "react-hot-toast";
import { useState } from "react";

export default function AlertDetail() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const [selectedPlaybook, setSelectedPlaybook] = useState("malware_response");

  const { data: alertData, isLoading } = useQuery({
    queryKey: ["alert", id],
    queryFn: () => alertsAPI.getAlert(id!),
    enabled: !!id,
  });

  const updateStatusMutation = useMutation({
    mutationFn: (status: string) => alertsAPI.updateStatus(id!, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["alert", id] });
      toast.success("Status updated successfully");
    },
  });

  const enrichMutation = useMutation({
    mutationFn: () => threatIntelAPI.enrichAlert(id!),
    onSuccess: () => {
      toast.success("Alert enriched with threat intelligence");
      queryClient.invalidateQueries({ queryKey: ["alert", id] });
    },
  });

  const executePlaybookMutation = useMutation({
    mutationFn: (playbook: string) =>
      playbooksAPI.execute(playbook, { alert: alert }),
    onSuccess: () => {
      toast.success("Playbook execution started");
    },
  });

  if (isLoading) {
    return (
      <div className="flex justify-center py-12">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  const alert = alertData?.data;

  if (!alert) {
    return <div className="text-center py-12">Alert not found</div>;
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center space-x-4">
          <button
            onClick={() => navigate("/alerts")}
            className="p-2 hover:bg-gray-100 rounded-lg"
          >
            <FiArrowLeft className="h-5 w-5" />
          </button>
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Alert Details</h2>
            <p className="text-gray-600">ID: {alert.id}</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <button
            onClick={() => enrichMutation.mutate()}
            disabled={enrichMutation.isPending}
            className="btn btn-secondary flex items-center space-x-2"
          >
            <FiShield />
            <span>Enrich</span>
          </button>
          <button
            onClick={() => executePlaybookMutation.mutate(selectedPlaybook)}
            disabled={executePlaybookMutation.isPending}
            className="btn btn-primary flex items-center space-x-2"
          >
            <FiPlay />
            <span>Run Playbook</span>
          </button>
        </div>
      </div>

      {/* Alert Info */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-6">
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Overview</h3>
            <div className="space-y-3">
              <div>
                <label className="text-sm text-gray-600">Severity</label>
                <div className="mt-1">
                  <span
                    className={`badge text-lg ${getSeverityColor(
                      alert.severity
                    )}`}
                  >
                    {alert.severity}
                  </span>
                </div>
              </div>
              <div>
                <label className="text-sm text-gray-600">Description</label>
                <p className="text-gray-900 mt-1">{alert.description}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Source</label>
                <p className="text-gray-900 mt-1">{alert.source || "SIEM"}</p>
              </div>
              <div>
                <label className="text-sm text-gray-600">Timestamp</label>
                <p className="text-gray-900 mt-1">
                  {formatDate(alert.timestamp)}
                </p>
              </div>
            </div>
          </div>

          {alert.raw_data && (
            <div className="card">
              <h3 className="text-lg font-semibold mb-4">Raw Data</h3>
              <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
                {JSON.stringify(alert.raw_data, null, 2)}
              </pre>
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Status</h3>
            <div className="space-y-2">
              <span className={`badge text-sm ${getStatusColor(alert.status)}`}>
                {alert.status}
              </span>
              <div className="mt-4 space-y-2">
                <button
                  onClick={() => updateStatusMutation.mutate("investigating")}
                  className="btn btn-secondary w-full"
                >
                  Mark Investigating
                </button>
                <button
                  onClick={() => updateStatusMutation.mutate("resolved")}
                  className="btn btn-success w-full flex items-center justify-center space-x-2"
                >
                  <FiCheck />
                  <span>Resolve</span>
                </button>
                <button
                  onClick={() => updateStatusMutation.mutate("false_positive")}
                  className="btn btn-secondary w-full flex items-center justify-center space-x-2"
                >
                  <FiX />
                  <span>False Positive</span>
                </button>
              </div>
            </div>
          </div>

          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Playbook</h3>
            <select
              className="input mb-3"
              value={selectedPlaybook}
              onChange={(e) => setSelectedPlaybook(e.target.value)}
            >
              <option value="malware_response">Malware Response</option>
              <option value="brute_force_response">Brute Force Response</option>
              <option value="suspicious_activity_investigation">
                Suspicious Activity
              </option>
            </select>
            <button
              onClick={() => executePlaybookMutation.mutate(selectedPlaybook)}
              disabled={executePlaybookMutation.isPending}
              className="btn btn-primary w-full flex items-center justify-center space-x-2"
            >
              <FiPlay />
              <span>Execute</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
