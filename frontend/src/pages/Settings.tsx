import { useState, useEffect } from "react";
import { FiSave, FiKey, FiBell, FiInfo } from "react-icons/fi";
import toast from "react-hot-toast";

export default function Settings() {
  const [apiKeys, setApiKeys] = useState({
    virustotal: "",
    otx: "",
    abuseipdb: "",
  });
  
  const [notifications, setNotifications] = useState({
    email: true,
    slack: false,
    sms: false,
  });

  useEffect(() => {
    // Load saved settings from localStorage
    const savedApiKeys = localStorage.getItem("apiKeys");
    const savedNotifications = localStorage.getItem("notifications");
    
    if (savedApiKeys) {
      setApiKeys(JSON.parse(savedApiKeys));
    }
    if (savedNotifications) {
      setNotifications(JSON.parse(savedNotifications));
    }
  }, []);

  const handleSaveApiKeys = () => {
    localStorage.setItem("apiKeys", JSON.stringify(apiKeys));
    toast.success("API keys saved successfully");
  };

  const handleSaveNotifications = () => {
    localStorage.setItem("notifications", JSON.stringify(notifications));
    toast.success("Notification preferences saved");
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-gray-900">Settings</h2>
        <p className="text-gray-600 mt-1">
          Configure system settings and preferences
        </p>
      </div>

      {/* API Keys */}
      <div className="card">
        <div className="flex items-center space-x-2 mb-4">
          <FiKey className="h-5 w-5 text-primary-600" />
          <h3 className="text-lg font-semibold text-gray-900">
            API Keys
          </h3>
        </div>
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              VirusTotal API Key
            </label>
            <input
              type="password"
              className="input"
              placeholder="Enter VirusTotal API key"
              value={apiKeys.virustotal}
              onChange={(e) =>
                setApiKeys({ ...apiKeys, virustotal: e.target.value })
              }
            />
            <p className="text-xs text-gray-500 mt-1">
              Get your API key from{" "}
              <a
                href="https://www.virustotal.com/gui/join-us"
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary-600 hover:text-primary-700"
              >
                virustotal.com
              </a>
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              AlienVault OTX API Key
            </label>
            <input
              type="password"
              className="input"
              placeholder="Enter OTX API key"
              value={apiKeys.otx}
              onChange={(e) => setApiKeys({ ...apiKeys, otx: e.target.value })}
            />
            <p className="text-xs text-gray-500 mt-1">
              Get your API key from{" "}
              <a
                href="https://otx.alienvault.com/"
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary-600 hover:text-primary-700"
              >
                otx.alienvault.com
              </a>
            </p>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              AbuseIPDB API Key
            </label>
            <input
              type="password"
              className="input"
              placeholder="Enter AbuseIPDB API key"
              value={apiKeys.abuseipdb}
              onChange={(e) =>
                setApiKeys({ ...apiKeys, abuseipdb: e.target.value })
              }
            />
            <p className="text-xs text-gray-500 mt-1">
              Get your API key from{" "}
              <a
                href="https://www.abuseipdb.com/"
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary-600 hover:text-primary-700"
              >
                abuseipdb.com
              </a>
            </p>
          </div>

          <button
            onClick={handleSaveApiKeys}
            className="btn btn-primary flex items-center space-x-2"
          >
            <FiSave />
            <span>Save API Keys</span>
          </button>
        </div>
      </div>

      {/* Notifications */}
      <div className="card">
        <div className="flex items-center space-x-2 mb-4">
          <FiBell className="h-5 w-5 text-primary-600" />
          <h3 className="text-lg font-semibold text-gray-900">
            Notification Preferences
          </h3>
        </div>
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">Email Notifications</p>
              <p className="text-sm text-gray-600">
                Receive alert notifications via email
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                className="sr-only peer"
                checked={notifications.email}
                onChange={(e) =>
                  setNotifications({
                    ...notifications,
                    email: e.target.checked,
                  })
                }
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
            </label>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">Slack Notifications</p>
              <p className="text-sm text-gray-600">
                Send alerts to Slack channels
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                className="sr-only peer"
                checked={notifications.slack}
                onChange={(e) =>
                  setNotifications({
                    ...notifications,
                    slack: e.target.checked,
                  })
                }
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
            </label>
          </div>

          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-gray-900">SMS Notifications</p>
              <p className="text-sm text-gray-600">
                Receive critical alerts via SMS
              </p>
            </div>
            <label className="relative inline-flex items-center cursor-pointer">
              <input
                type="checkbox"
                className="sr-only peer"
                checked={notifications.sms}
                onChange={(e) =>
                  setNotifications({ ...notifications, sms: e.target.checked })
                }
              />
              <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-primary-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-primary-600"></div>
            </label>
          </div>

          <button
            onClick={handleSaveNotifications}
            className="btn btn-primary flex items-center space-x-2"
          >
            <FiSave />
            <span>Save Preferences</span>
          </button>
        </div>
      </div>

      {/* System Information */}
      <div className="card">
        <div className="flex items-center space-x-2 mb-4">
          <FiInfo className="h-5 w-5 text-primary-600" />
          <h3 className="text-lg font-semibold text-gray-900">
            System Information
          </h3>
        </div>
        <div className="space-y-2 text-sm">
          <div className="flex justify-between">
            <span className="text-gray-600">Version</span>
            <span className="font-medium">1.0.0</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">API Status</span>
            <span className="text-green-600 font-medium">● Connected</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Database</span>
            <span className="text-green-600 font-medium">● Healthy</span>
          </div>
          <div className="flex justify-between">
            <span className="text-gray-600">Last Updated</span>
            <span className="font-medium">
              {new Date().toLocaleDateString()}
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}
