import { useQuery } from "@tanstack/react-query";
import { mlAPI } from "../lib/api";
import { FiCpu, FiActivity, FiTrendingUp } from "react-icons/fi";

export default function MachineLearning() {
  const { data: modelsData, isLoading } = useQuery({
    queryKey: ["ml-models"],
    queryFn: () => mlAPI.getModels(),
    refetchInterval: 60000,
  });

  const models = modelsData?.data?.models || [];

  const getStatusColor = (status: string) => {
    switch (status) {
      case "trained":
        return "bg-green-100 text-green-800";
      case "training":
        return "bg-blue-100 text-blue-800";
      case "failed":
        return "bg-red-100 text-red-800";
      default:
        return "bg-gray-100 text-gray-800";
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Machine Learning</h2>
        <p className="text-gray-600 mt-1">
          Anomaly detection and alert classification
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Active Models</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">
                {models.filter((m: any) => m.status === "trained").length}
              </p>
            </div>
            <div className="p-3 bg-purple-100 rounded-lg">
              <FiCpu className="h-8 w-8 text-purple-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">24h Predictions</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">1,247</p>
            </div>
            <div className="p-3 bg-blue-100 rounded-lg">
              <FiActivity className="h-8 w-8 text-blue-600" />
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-gray-600 text-sm">Anomalies Detected</p>
              <p className="text-3xl font-bold text-gray-900 mt-1">23</p>
            </div>
            <div className="p-3 bg-orange-100 rounded-lg">
              <FiTrendingUp className="h-8 w-8 text-orange-600" />
            </div>
          </div>
        </div>
      </div>

      {/* ML Models */}
      <div className="card">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">ML Models</h3>
        {isLoading ? (
          <div className="flex justify-center py-8">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
          </div>
        ) : (
          <div className="space-y-4">
            {models.map((model: any) => (
              <div
                key={model.id}
                className="border border-gray-200 rounded-lg p-4 hover:border-primary-300 transition"
              >
                <div className="flex items-start justify-between">
                  <div className="flex-1">
                    <div className="flex items-center space-x-3">
                      <h4 className="font-semibold text-gray-900">
                        {model.name}
                      </h4>
                      <span className={`badge ${getStatusColor(model.status)}`}>
                        {model.status}
                      </span>
                    </div>
                    <div className="mt-2 space-y-1 text-sm text-gray-600">
                      <p>Type: {model.model_type}</p>
                      <p>Algorithm: {model.algorithm}</p>
                    </div>
                    {model.metrics && (
                      <div className="mt-3 grid grid-cols-2 md:grid-cols-4 gap-4">
                        <div>
                          <p className="text-xs text-gray-500">Accuracy</p>
                          <p className="font-semibold text-gray-900">
                            {(model.metrics.accuracy * 100).toFixed(1)}%
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">Precision</p>
                          <p className="font-semibold text-gray-900">
                            {(model.metrics.precision * 100).toFixed(1)}%
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">Recall</p>
                          <p className="font-semibold text-gray-900">
                            {(model.metrics.recall * 100).toFixed(1)}%
                          </p>
                        </div>
                        <div>
                          <p className="text-xs text-gray-500">F1 Score</p>
                          <p className="font-semibold text-gray-900">
                            {(model.metrics.f1_score * 100).toFixed(1)}%
                          </p>
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
            {models.length === 0 && (
              <p className="text-center text-gray-500 py-8">
                No ML models configured
              </p>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
