import { useState, useEffect } from 'react'
import { Clock, Pause, Play, Calendar, Settings, RefreshCw } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import StatusBadge from '../components/StatusBadge'
import { getScheduleConfig, updateScheduleConfig, getSchedules, pauseScheduler, resumeScheduler, getScheduleStatus } from '../api'
import toast from 'react-hot-toast'

export default function Scheduler() {
  const [config, setConfig] = useState(null)
  const [schedules, setSchedules] = useState([])
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(true)
  const [editing, setEditing] = useState(false)

  const fetchData = async () => {
    try {
      const [configRes, schedulesRes, statusRes] = await Promise.all([
        getScheduleConfig(),
        getSchedules({ status: 'pending' }),
        getScheduleStatus(),
      ])
      setConfig(configRes)
      setSchedules(schedulesRes.results || schedulesRes)
      setStatus(statusRes)
    } catch (error) {
      toast.error('Failed to load scheduler data')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const handlePause = async () => {
    try {
      await pauseScheduler({ reason: 'Manual pause' })
      toast.success('Scheduler paused')
      fetchData()
    } catch (error) {
      toast.error('Failed to pause scheduler')
    }
  }

  const handleResume = async () => {
    try {
      await resumeScheduler()
      toast.success('Scheduler resumed')
      fetchData()
    } catch (error) {
      toast.error('Failed to resume scheduler')
    }
  }

  const handleSaveConfig = async () => {
    try {
      await updateScheduleConfig(config)
      toast.success('Settings saved')
      setEditing(false)
    } catch (error) {
      toast.error('Failed to save settings')
    }
  }

  if (loading) return <LoadingSpinner size="lg" text="Loading scheduler..." />

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Scheduler</h1>
          <p className="text-gray-400 mt-1">Manage post scheduling and automation</p>
        </div>
        <div className="flex items-center gap-3">
          {status?.is_paused ? (
            <button onClick={handleResume} className="btn-success">
              <Play className="w-4 h-4" />
              Resume
            </button>
          ) : (
            <button onClick={handlePause} className="btn-danger">
              <Pause className="w-4 h-4" />
              Pause
            </button>
          )}
        </div>
      </div>

      {/* Status */}
      <div className="card">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className={`w-3 h-3 rounded-full ${status?.is_paused ? 'bg-amber-400' : 'bg-emerald-400 animate-pulse'}`} />
            <span className="text-lg font-medium text-white">
              {status?.is_paused ? 'Scheduler Paused' : 'Scheduler Active'}
            </span>
          </div>
          <div className="text-sm text-gray-400">
            Next post: {status?.next_post_at ? new Date(status.next_post_at).toLocaleString() : 'Not scheduled'}
          </div>
        </div>
      </div>

      {/* Configuration */}
      <div className="card">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-white flex items-center gap-2">
            <Settings className="w-5 h-5" />
            Configuration
          </h2>
          <button onClick={() => setEditing(!editing)} className="btn-secondary text-sm">
            {editing ? 'Cancel' : 'Edit'}
          </button>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <label className="block text-sm text-gray-400 mb-1">Daily Post Count</label>
            {editing ? (
              <input
                type="number"
                value={config?.daily_post_count || 2}
                onChange={(e) => setConfig({ ...config, daily_post_count: parseInt(e.target.value) })}
                className="input-field w-full"
              />
            ) : (
              <p className="text-white text-lg font-medium">{config?.daily_post_count || 2}</p>
            )}
          </div>

          <div>
            <label className="block text-sm text-gray-400 mb-1">AI Provider</label>
            {editing ? (
              <select
                value={config?.ai_provider || 'openrouter'}
                onChange={(e) => setConfig({ ...config, ai_provider: e.target.value })}
                className="input-field w-full"
              >
                <option value="openai">OpenAI</option>
                <option value="openrouter">OpenRouter</option>
                <option value="gemini">Gemini</option>
              </select>
            ) : (
              <p className="text-white text-lg font-medium capitalize">{config?.ai_provider || 'openrouter'}</p>
            )}
          </div>

          <div>
            <label className="block text-sm text-gray-400 mb-1">Post Tone</label>
            {editing ? (
              <select
                value={config?.tone || 'professional'}
                onChange={(e) => setConfig({ ...config, tone: e.target.value })}
                className="input-field w-full"
              >
                <option value="professional">Professional</option>
                <option value="casual">Casual</option>
                <option value="informative">Informative</option>
                <option value="engaging">Engaging</option>
              </select>
            ) : (
              <p className="text-white text-lg font-medium capitalize">{config?.tone || 'professional'}</p>
            )}
          </div>

          <div>
            <label className="block text-sm text-gray-400 mb-1">Language</label>
            {editing ? (
              <select
                value={config?.language || 'en'}
                onChange={(e) => setConfig({ ...config, language: e.target.value })}
                className="input-field w-full"
              >
                <option value="en">English</option>
                <option value="fa">Persian</option>
                <option value="ar">Arabic</option>
              </select>
            ) : (
              <p className="text-white text-lg font-medium uppercase">{config?.language || 'en'}</p>
            )}
          </div>
        </div>

        {editing && (
          <button onClick={handleSaveConfig} className="btn-primary mt-4">
            Save Changes
          </button>
        )}
      </div>

      {/* Scheduled Posts */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Calendar className="w-5 h-5" />
          Upcoming Posts
        </h2>

        {schedules.length === 0 ? (
          <p className="text-gray-400 text-center py-4">No scheduled posts</p>
        ) : (
          <div className="space-y-3">
            {schedules.map((schedule) => (
              <div key={schedule.id} className="flex items-center justify-between p-3 bg-dark-900/50 rounded-xl">
                <div className="flex items-center gap-3">
                  <Clock className="w-5 h-5 text-amber-400" />
                  <div>
                    <p className="text-white font-medium">{schedule.post_title}</p>
                    <p className="text-sm text-gray-400">
                      {new Date(schedule.scheduled_at).toLocaleString()}
                    </p>
                  </div>
                </div>
                <StatusBadge status={schedule.status} />
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
