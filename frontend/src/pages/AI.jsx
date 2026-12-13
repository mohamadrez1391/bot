import { useState, useEffect } from 'react'
import { Brain, Activity, DollarSign, Zap, RefreshCw, Check, X } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import StatusBadge from '../components/StatusBadge'
import { getAIProviders, getAIHealth, getAIStats } from '../api'
import toast from 'react-hot-toast'

export default function AI() {
  const [providers, setProviders] = useState([])
  const [health, setHealth] = useState({})
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  const fetchData = async () => {
    try {
      const [providersRes, healthRes, statsRes] = await Promise.all([
        getAIProviders(),
        getAIHealth(),
        getAIStats(),
      ])
      setProviders(providersRes.results || providersRes)
      setHealth(healthRes)
      setStats(statsRes)
    } catch (error) {
      toast.error('Failed to load AI data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  if (loading) return <LoadingSpinner size="lg" text="Loading AI status..." />

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">AI Control Center</h1>
          <p className="text-gray-400 mt-1">Monitor and manage AI providers</p>
        </div>
        <button onClick={fetchData} className="btn-secondary">
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Health Status */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Activity className="w-5 h-5" />
          Provider Health
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {Object.entries(health).map(([provider, status]) => (
            <div key={provider} className="p-4 bg-dark-900/50 rounded-xl">
              <div className="flex items-center justify-between">
                <span className="font-medium text-white capitalize">{provider}</span>
                {status.status === 'healthy' ? (
                  <Check className="w-5 h-5 text-emerald-400" />
                ) : status.status === 'not_configured' ? (
                  <X className="w-5 h-5 text-gray-400" />
                ) : (
                  <X className="w-5 h-5 text-red-400" />
                )}
              </div>
              <p className={`text-sm mt-2 ${
                status.status === 'healthy' ? 'text-emerald-400' : 'text-gray-400'
              }`}>
                {status.status}
              </p>
              {status.model && (
                <p className="text-xs text-gray-500 mt-1">Model: {status.model}</p>
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Providers */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Brain className="w-5 h-5" />
          Configured Providers
        </h2>
        <div className="space-y-3">
          {providers.map((provider) => (
            <div key={provider.id} className="flex items-center justify-between p-4 bg-dark-900/50 rounded-xl">
              <div className="flex items-center gap-4">
                <div className={`w-10 h-10 rounded-xl flex items-center justify-center ${
                  provider.is_active ? 'bg-primary-500/20' : 'bg-dark-700'
                }`}>
                  <Brain className={`w-5 h-5 ${provider.is_active ? 'text-primary-400' : 'text-gray-500'}`} />
                </div>
                <div>
                  <p className="font-medium text-white">{provider.name}</p>
                  <p className="text-sm text-gray-400">{provider.model_name}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <StatusBadge status={provider.is_active ? 'active' : 'inactive'} />
                <span className="text-sm text-gray-400">Priority: {provider.priority}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Usage Stats */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Zap className="w-5 h-5" />
          Usage Statistics
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-2xl font-bold text-white">{stats?.total_requests || 0}</p>
            <p className="text-sm text-gray-400">Total Requests</p>
          </div>
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-2xl font-bold text-primary-400">{stats?.total_input_tokens?.toLocaleString() || 0}</p>
            <p className="text-sm text-gray-400">Input Tokens</p>
          </div>
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-2xl font-bold text-emerald-400">{stats?.total_output_tokens?.toLocaleString() || 0}</p>
            <p className="text-sm text-gray-400">Output Tokens</p>
          </div>
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-2xl font-bold text-amber-400">${stats?.total_cost || '0.00'}</p>
            <p className="text-sm text-gray-400">Total Cost</p>
          </div>
        </div>
      </div>
    </div>
  )
}
