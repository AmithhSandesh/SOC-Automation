import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { playbooksAPI } from "../lib/api";
import { FiPlay, FiClock, FiCheckCircle, FiXCircle } from "react-icons/fi";
import toast from "react-hot-toast";
import { formatRelativeTime } from "../lib/utils";

export default function Playbooks() {
  const [selectedPlaybook, setSelectedPlaybook] = useState("malware_response");
  const [context, setContext] = useState('{"alert": {"id": "example"}}');

  const { data: executions } = useQuery({
    queryKey: ["playbook-executions"],
    queryFn: () => playbooksAPI.getExecutions({ limit: 10 }),
    refetchInterval: 10000,
  });

  const executeMutation = useMutation({
    mutationFn: () =>
      playbooksAPI.execute(selectedPlaybook, JSON.parse(context)),
    onSuccess: () => {
      toast.success("Playbook execution started");
    },
    onError: () => {
      toast.error("Failed to execute playbook");
    },
  });

  const playbooks = [
    {
      id: "malware_response",
      name: "Malware Response",
      description: "Automated response for malware detection alerts",
      steps: 5,
    },
    {
      id: "brute_force_response",
      name: "Brute Force Response",
      description: "Response workflow for brute force attacks",
      steps: 4,
    },
    {
      id: "suspicious_activity_investigation",
      name: "Suspicious Activity Investigation",
      description: "Investigation workflow for suspicious activities",
      steps: 6,
    },
  ];

  const handleExecute = () => {
    try {
      JSON.parse(context);
      executeMutation.mutate();
    } catch (e) {
      toast.error("Invalid JSON context");
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "completed":
        return <FiCheckCircle className="text-success-600" />;
      case "failed":
        return <FiXCircle className="text-danger-600" />;
      case "running":
        return <FiClock className="text-warning-600 animate-spin" />;
      default:
        return <FiClock className="text-gray-600" />;
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">SOAR Playbooks</h2>
        <p className="text-gray-600 mt-1">Automated response workflows</p>
      </div>

      {/* Playbook Selection */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {playbooks.map((playbook) => (
          <div
            key={playbook.id}
            className={`card cursor-pointer transition-all ${
              selectedPlaybook === playbook.id
                ? "ring-2 ring-primary-500 border-primary-500"
                : "hover:shadow-lg"
            }`}
            onClick={() => setSelectedPlaybook(playbook.id)}
          >
            <h3 className="font-semibold text-lg mb-2">{playbook.name}</h3>
            <p className="text-sm text-gray-600 mb-4">{playbook.description}</p>
            <div className="flex items-center text-sm text-gray-500">
              <FiPlay className="mr-1" />
              <span>{playbook.steps} steps</span>
            </div>
          </div>
        ))}
      </div>

      {/* Execution */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Execute Playbook</h3>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Playbook
            </label>
            <select
              className="input"
              value={selectedPlaybook}
              onChange={(e) => setSelectedPlaybook(e.target.value)}
            >
              {playbooks.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Context (JSON)
            </label>
            <textarea
              className="input font-mono text-sm"
              rows={6}
              value={context}
              onChange={(e) => setContext(e.target.value)}
              placeholder='{"alert": {"id": "123", "severity": "high"}}'
            />
          </div>
          <button
            onClick={handleExecute}
            disabled={executeMutation.isPending}
            className="btn btn-primary flex items-center space-x-2"
          >
            <FiPlay />
            <span>
              {executeMutation.isPending ? "Executing..." : "Execute Playbook"}
            </span>
          </button>
        </div>
      </div>

      {/* Recent Executions */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">Recent Executions</h3>
        <div className="space-y-3">
          {executions?.data?.executions?.map((execution: any) => (
            <div
              key={execution.id}
              className="flex items-center justify-between p-4 bg-gray-50 rounded-lg"
            >
              <div className="flex items-center space-x-3">
                {getStatusIcon(execution.status)}
                <div>
                  <p className="font-medium">{execution.playbook_name}</p>
                  <p className="text-sm text-gray-600">
                    {formatRelativeTime(execution.started_at)}
                  </p>
                </div>
              </div>
              <span className="badge badge-info">{execution.status}</span>
            </div>
          ))}
          {(!executions?.data?.executions || executions.data.executions.length === 0) && (
            <p className="text-center text-gray-500 py-4">No executions yet</p>
          )}
        </div>
      </div>
    </div>
  );
}
