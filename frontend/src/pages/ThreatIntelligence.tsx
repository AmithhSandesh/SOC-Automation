import { useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { threatIntelAPI } from "../lib/api";
import {
  FiSearch,
  FiAlertCircle,
  FiCheckCircle,
  FiXCircle,
  FiGlobe,
  FiHash,
  FiLink,
} from "react-icons/fi";
import toast from "react-hot-toast";

export default function ThreatIntelligence() {
  const [iocValue, setIocValue] = useState("");
  const [iocType, setIocType] = useState("ip");
  const [result, setResult] = useState<any>(null);

  const { data: indicators } = useQuery({
    queryKey: ["threat-indicators"],
    queryFn: () => threatIntelAPI.getIndicators({ limit: 50 }),
    refetchInterval: 60000,
  });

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

  const getTypeIcon = (type: string) => {
    switch (type?.toLowerCase()) {
      case "ip":
      case "ipv4":
        return <FiGlobe className="text-blue-600" />;
      case "domain":
      case "url":
        return <FiLink className="text-purple-600" />;
      case "hash":
      case "md5":
      case "sha256":
        return <FiHash className="text-orange-600" />;
      default:
        return <FiAlertCircle className="text-gray-600" />;
    }
  };

  const getThreatLevelColor = (level: string) => {
    switch (level?.toLowerCase()) {
      case "critical":
      case "high":
        return "bg-red-100 text-red-800";
      case "medium":
        return "bg-yellow-100 text-yellow-800";
      case "low":
        return "bg-green-100 text-green-800";
      default:
        return "bg-gray-100 text-gray-800";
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

      {/* Known Indicators */}
      <div className="card">
        <h3 className="text-lg font-semibold mb-4">
          Known Indicators ({indicators?.data?.count || 0})
        </h3>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Type
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Indicator
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Threat Level
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Source
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Tags
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {indicators?.data?.indicators?.slice(0, 10).map((indicator: any) => (
                <tr key={indicator.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <div className="flex items-center space-x-2">
                      {getTypeIcon(indicator.ioc_type)}
                      <span className="text-sm text-gray-600">
                        {indicator.ioc_type}
                      </span>
                    </div>
                  </td>
                  <td className="px-4 py-3 font-mono text-xs text-gray-900">
                    {indicator.ioc_value?.substring(0, 50)}
                    {indicator.ioc_value?.length > 50 ? "..." : ""}
                  </td>
                  <td className="px-4 py-3">
                    <span
                      className={`badge ${getThreatLevelColor(
                        indicator.threat_level
                      )}`}
                    >
                      {indicator.threat_level}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-600">
                    {indicator.source}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex flex-wrap gap-1">
                      {indicator.tags?.slice(0, 2).map((tag: string, idx: number) => (
                        <span
                          key={idx}
                          className="badge badge-info text-xs"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {(!indicators?.data?.indicators || indicators.data.indicators.length === 0) && (
            <p className="text-center text-gray-500 py-8">
              No indicators found
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
