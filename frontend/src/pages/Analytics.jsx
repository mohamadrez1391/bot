import { useState, useEffect } from 'react'
import { BarChart3, TrendingUp, Eye, Heart, MessageSquare, RefreshCw } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import LoadingSpinner from '../components/LoadingSpinner'
import { getAnalyticsDashboard } from '../api'
import toast from 'react-hot-toast'

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']

export default function Analytics() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  const fetchData = async () => {
    try {
      const result = await getAnalyticsDashboard()
      setData(result)
    } catch (error) {
      toast.error('Failed to load analytics')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  if (loading) return <LoadingSpinner size="lg" text="Loading analytics..." />

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Analytics</h1>
          <p className="text-gray-400 mt-1">Track your channel performance</p>
        </div>
        <button onClick={fetchData} className="btn-secondary">
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-primary-500/20">
              <Eye className="w-6 h-6 text-primary-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{data?.engagement?.total_views?.toLocaleString() || 0}</p>
              <p className="text-sm text-gray-400">Total Views</p>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-red-500/20">
              <Heart className="w-6 h-6 text-red-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{data?.engagement?.total_reactions || 0}</p>
              <p className="text-sm text-gray-400">Reactions</p>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-blue-500/20">
              <MessageSquare className="w-6 h-6 text-blue-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{data?.engagement?.total_comments || 0}</p>
              <p className="text-sm text-gray-400">Comments</p>
            </div>
          </div>
        </div>
        <div className="stat-card">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-xl bg-emerald-500/20">
              <TrendingUp className="w-6 h-6 text-emerald-400" />
            </div>
            <div>
              <p className="text-2xl font-bold text-white">{data?.engagement?.week_views?.toLocaleString() || 0}</p>
              <p className="text-sm text-gray-400">This Week</p>
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Daily Trend */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Daily Views</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={data?.daily_trend || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="date" stroke="#64748b" tickFormatter={(v) => new Date(v).toLocaleDateString('en', { weekday: 'short' })} />
                <YAxis stroke="#64748b" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: '1px solid #334155',
                    borderRadius: '12px',
                  }}
                />
                <Bar dataKey="views" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Top Posts */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">Top Posts</h2>
          <div className="space-y-3">
            {data?.top_posts?.length > 0 ? (
              data.top_posts.map((post, index) => (
                <div key={post.id} className="flex items-center gap-3 p-3 bg-dark-900/50 rounded-xl">
                  <span className="text-lg font-bold text-primary-400">#{index + 1}</span>
                  <div className="flex-1 min-w-0">
                    <p className="text-white truncate">{post.title}</p>
                    <p className="text-sm text-gray-400">{post.views} views</p>
                  </div>
                  <div className="flex items-center gap-2 text-sm">
                    <Heart className="w-4 h-4 text-red-400" />
                    <span className="text-gray-300">{post.reactions}</span>
                  </div>
                </div>
              ))
            ) : (
              <p className="text-gray-400 text-center py-4">No data available</p>
            )}
          </div>
        </div>
      </div>

      {/* Post Stats */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Post Statistics</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-3xl font-bold text-white">{data?.posts?.total || 0}</p>
            <p className="text-sm text-gray-400">Total Posts</p>
          </div>
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-3xl font-bold text-emerald-400">{data?.posts?.published || 0}</p>
            <p className="text-sm text-gray-400">Published</p>
          </div>
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-3xl font-bold text-amber-400">{data?.posts?.scheduled || 0}</p>
            <p className="text-sm text-gray-400">Scheduled</p>
          </div>
          <div className="text-center p-4 bg-dark-900/50 rounded-xl">
            <p className="text-3xl font-bold text-blue-400">{data?.posts?.this_week || 0}</p>
            <p className="text-sm text-gray-400">This Week</p>
          </div>
        </div>
      </div>
    </div>
  )
}
