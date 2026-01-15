import { useQuery } from "@tanstack/react-query";
import { correlationAPI } from "../lib/api";
import { FiActivity, FiCheckCircle, FiClock } from "react-icons/fi";

export default function Correlation() {
  const { data: stats, isLoading: statsLoading } = useQuery({
    queryKey: ["correlation-stats"],
    queryFn: () => correlationAPI.getStatistics(),
    refetchInterval: 30000,
  });

  const { data: rulesData, isLoading: rulesLoading } = useQuery({
    queryKey: ["correlation-rules"],
    queryFn: () => correlationAPI.getRules(),
    refetchInterval: 60000,
  });

  const rules = rulesData?.data?.rules || [];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Event Correlation</h2>
        <p className="text-gray-600 mt-1">
          Real-time correlation rules and incidents
        </p>
      </div>

      {/* Statistics */}
      {statsLoading ? (
        <div className="flex justify-center py-8">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">Active Rules</p>
                <p className="text-3xl font-bold text-gray-900 mt-1">
                  {stats?.data?.active_rules || 0}
                </p>
              </div>
              <div className="p-3 bg-green-100 rounded-lg">
                <FiCheckCircle className="h-8 w-8 text-green-600" />
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">24h Correlations</p>
                <p className="text-3xl font-bold text-gray-900 mt-1">
                  {stats?.data?.correlations_24h || 0}
                </p>
              </div>
              <div className="p-3 bg-blue-100 rounded-lg">
                <FiActivity className="h-8 w-8 text-blue-600" />
              </div>
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-gray-600 text-sm">High Confidence</p>
                <p className="text-3xl font-bold text-gray-900 mt-1">
                  {stats?.data?.high_confidence || 0}
                </p>
              </div>
              <div className="p-3 bg-orange-100 rounded-lg">
                <FiClock className="h-8 w-8 text-orange-600" />
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Correlation Rules */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">
          Correlation Rules
        </h3>
        {rulesLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <div className="space-y-4">
            {rules.map((rule: any, index: number) => (
              <div
                key={index}
                className="border border-gray-200 rounded-lg p-4 hover:border-primary-300 transition"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <h4 className="font-semibold text-gray-900">
                        {rule.name}
                      </h4>
                      <span
                        className={`badge ${
                          rule.enabled
                            ? "bg-green-100 text-green-800"
                            : "bg-gray-100 text-gray-800"
                        }`}
                      >
                        {rule.enabled ? "Enabled" : "Disabled"}
                      </span>
                    </div>
                    <p className="text-sm text-gray-600 mt-1">
                      {rule.description}
                    </p>
                    <div className="flex items-center space-x-4 mt-3 text-sm text-gray-500">
                      <span>
                        Conditions: {rule.conditions?.join(", ") || "N/A"}
                      </span>
                      <span>•</span>
                      <span>Time Window: {rule.time_window}</span>
                      <span>•</span>
                      <span>Threshold: {rule.threshold}</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
            {rules.length === 0 && (
              <p className="text-center text-gray-500 py-8">
                No correlation rules configured
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
