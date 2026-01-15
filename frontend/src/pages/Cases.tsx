import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { casesAPI } from "../lib/api";
import { useState } from "react";
import {
  FiPlus,
  FiSearch,
  FiFolder,
  FiX,
} from "react-icons/fi";
import { formatDate, getSeverityColor, getStatusColor } from "../lib/utils";
import toast from "react-hot-toast";

export default function Cases() {
  const [search, setSearch] = useState("");
  const [isCreateModalOpen, setIsCreateModalOpen] = useState(false);
  const [newCase, setNewCase] = useState({
    title: "",
    description: "",
    severity: "medium",
  });
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["cases", search],
    queryFn: () => casesAPI.getCases({ search, limit: 50 }),
    refetchInterval: 30000,
  });

  const createMutation = useMutation({
    mutationFn: (caseData: any) => casesAPI.createCase(caseData),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["cases"] });
      setIsCreateModalOpen(false);
      setNewCase({ title: "", description: "", severity: "medium" });
      toast.success("Case created successfully");
    },
    onError: () => {
      toast.error("Failed to create case");
    },
  });

  const cases = data?.data?.cases || [];

  const handleCreateCase = (e: any) => {
    e.preventDefault();
    if (!newCase.title || !newCase.description) {
      toast.error("Please fill in all required fields");
      return;
    }
    createMutation.mutate(newCase);
  };

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Case Management</h2>
          <p className="text-gray-600 mt-1">
            TheHive case management integration
          </p>
        </div>
        <button
          onClick={() => setIsCreateModalOpen(true)}
          className="btn btn-primary flex items-center space-x-2"
        >
          <FiPlus />
          <span>Create Case</span>
        </button>
      </div>

      {/* Search */}
      <div className="card">
        <div className="relative">
          <FiSearch className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400" />
          <input
            type="text"
            placeholder="Search cases..."
            className="input pl-10"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      {/* Cases List */}
      <div className="card">
        {isLoading ? (
          <div className="flex justify-center py-12">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <div className="space-y-4">
            {cases.map((caseItem: any) => (
              <div
                key={caseItem.id}
                className="border border-gray-200 rounded-lg p-4 hover:border-primary-300 transition"
              >
                <div className="flex items-start justify-between">
                  <div className="flex items-start space-x-3">
                    <div className="p-2 bg-blue-100 rounded-lg">
                      <FiFolder className="h-5 w-5 text-blue-600" />
                    </div>
                    <div>
                      <div className="flex items-center space-x-2">
                        <h4 className="font-semibold text-gray-900">
                          {caseItem.title}
                        </h4>
                        <span className="text-xs text-gray-500">
                          #{caseItem.case_id}
                        </span>
                      </div>
                      <p className="text-sm text-gray-600 mt-1">
                        {caseItem.description}
                      </p>
                      <div className="flex items-center space-x-3 mt-2">
                        <span
                          className={`badge ${getSeverityColor(
                            caseItem.severity
                          )}`}
                        >
                          {caseItem.severity}
                        </span>
                        <span
                          className={`badge ${getStatusColor(caseItem.status)}`}
                        >
                          {caseItem.status}
                        </span>
                        <span className="text-xs text-gray-500">
                          {formatDate(caseItem.created_at)}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            ))}
            {cases.length === 0 && (
              <p className="text-center text-gray-500 py-8">No cases found</p>
            )}
          </div>
        )}
      </div>

      {/* Create Case Modal */}
      {isCreateModalOpen && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
          <div className="bg-white rounded-lg p-6 max-w-md w-full mx-4">
            <div className="flex items-center justify-between mb-4">
              <h3 className="text-lg font-semibold text-gray-900">
                Create New Case
              </h3>
              <button
                onClick={() => setIsCreateModalOpen(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <FiX className="h-5 w-5" />
              </button>
            </div>
            <form onSubmit={handleCreateCase} className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Title *
                </label>
                <input
                  type="text"
                  className="input"
                  value={newCase.title}
                  onChange={(e) =>
                    setNewCase({ ...newCase, title: e.target.value })
                  }
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Description *
                </label>
                <textarea
                  className="input"
                  rows={4}
                  value={newCase.description}
                  onChange={(e) =>
                    setNewCase({ ...newCase, description: e.target.value })
                  }
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Severity
                </label>
                <select
                  className="input"
                  value={newCase.severity}
                  onChange={(e) =>
                    setNewCase({ ...newCase, severity: e.target.value })
                  }
                >
                  <option value="low">Low</option>
                  <option value="medium">Medium</option>
                  <option value="high">High</option>
                  <option value="critical">Critical</option>
                </select>
              </div>
              <div className="flex justify-end space-x-3">
                <button
                  type="button"
                  onClick={() => setIsCreateModalOpen(false)}
                  className="btn btn-secondary"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={createMutation.isPending}
                >
                  {createMutation.isPending ? "Creating..." : "Create Case"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
