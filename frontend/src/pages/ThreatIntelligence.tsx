import { useState } from "react";
import { useMutation } from "@tanstack/react-query";
import { threatIntelAPI } from "../lib/api";
import {
  FiSearch,
  FiAlertCircle,
  FiCheckCircle,
  FiXCircle,
} from "react-icons/fi";
import toast from "react-hot-toast";

export default function ThreatIntelligence() {
  const [iocValue, setIocValue] = useState("");
  const [iocType, setIocType] = useState("ip");
  const [result, setResult] = useState<any>(null);

  const enrichMutation = useMutation({
    mutationFn: () => threatIntelAPI.enrichIOC(iocValue, iocType),
    onSuccess: (data) => {
      setResult(data.data);
      toast.success("IOC enriched successfully");
    },
    onError: () => {
      toast.error("Failed to enrich IOC");
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!iocValue.trim()) {
      toast.error("Please enter an IOC value");
      return;
    }
    enrichMutation.mutate();
  };

  const getVerdictColor = (verdict: string) => {
    switch (verdict?.toLowerCase()) {
      case "malicious":
        return "text-danger-600 bg-danger-100";
      case "suspicious":
        return "text-warning-600 bg-warning-100";
      case "clean":
        return "text-success-600 bg-success-100";
      default:
        return "text-gray-600 bg-gray-100";
    }
  };

  const getVerdictIcon = (verdict: string) => {
    switch (verdict?.toLowerCase()) {
      case "malicious":
        return <FiXCircle className="text-danger-600" />;
      case "suspicious":
        return <FiAlertCircle className="text-warning-600" />;
      case "clean":
        return <FiCheckCircle className="text-success-600" />;
      default:
        return null;
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">
          Threat Intelligence
        </h2>
        <p className="text-gray-600 mt-1">
          Enrich IOCs with threat intelligence data
        </p>
      </div>

      {/* Search Form */}
      <div className="card">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                IOC Value
              </label>
              <input
                type="text"
                placeholder="Enter IP, domain, hash, or URL..."
                className="input"
                value={iocValue}
                onChange={(e) => setIocValue(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                IOC Type
              </label>
              <select
                className="input"
                value={iocType}
                onChange={(e) => setIocType(e.target.value)}
              >
                <option value="ip">IP Address</option>
                <option value="domain">Domain</option>
                <option value="url">URL</option>
                <option value="hash">File Hash</option>
              </select>
            </div>
          </div>
          <button
            type="submit"
            disabled={enrichMutation.isPending}
            className="btn btn-primary flex items-center space-x-2"
          >
            <FiSearch />
            <span>
              {enrichMutation.isPending ? "Enriching..." : "Enrich IOC"}
            </span>
          </button>
        </form>
      </div>

      {/* Results */}
      {result && (
        <div className="space-y-6">
          {/* Overall Verdict */}
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Verdict</h3>
            <div className="flex items-center space-x-3">
              {getVerdictIcon(result.verdict)}
              <span
                className={`badge text-lg ${getVerdictColor(result.verdict)}`}
              >
                {result.verdict}
              </span>
              <span className="text-gray-600">
                Confidence: {result.confidence}%
              </span>
            </div>
          </div>

          {/* Source Details */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* VirusTotal */}
            {result.virustotal && (
              <div className="card">
                <h4 className="font-semibold mb-3">VirusTotal</h4>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Malicious:</span>
                    <span className="font-medium">
                      {result.virustotal.malicious || 0}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Suspicious:</span>
                    <span className="font-medium">
                      {result.virustotal.suspicious || 0}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Harmless:</span>
                    <span className="font-medium">
                      {result.virustotal.harmless || 0}
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* MISP */}
            {result.misp && (
              <div className="card">
                <h4 className="font-semibold mb-3">MISP</h4>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Events:</span>
                    <span className="font-medium">
                      {result.misp.event_count || 0}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Attributes:</span>
                    <span className="font-medium">
                      {result.misp.attribute_count || 0}
                    </span>
                  </div>
                </div>
              </div>
            )}

            {/* OTX */}
            {result.otx && (
              <div className="card">
                <h4 className="font-semibold mb-3">AlienVault OTX</h4>
                <div className="space-y-2 text-sm">
                  <div className="flex justify-between">
                    <span className="text-gray-600">Pulses:</span>
                    <span className="font-medium">
                      {result.otx.pulse_count || 0}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span className="text-gray-600">Reputation:</span>
                    <span className="font-medium">
                      {result.otx.reputation || "Unknown"}
                    </span>
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Raw Data */}
          <div className="card">
            <h3 className="text-lg font-semibold mb-4">Raw Response</h3>
            <pre className="bg-gray-50 p-4 rounded-lg overflow-x-auto text-sm">
              {JSON.stringify(result, null, 2)}
            </pre>
          </div>
        </div>
      )}
    </div>
  );
}
