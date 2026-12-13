import { useState, useEffect } from 'react'
import {
  Bot, Brain, Clock, FileText, MessageSquare, Eye,
  Heart, AlertTriangle, RefreshCw, Play, Pause,
  TrendingUp, Zap, Activity
} from 'lucide-react'
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import StatCard from '../components/StatCard'
import LoadingSpinner from '../components/LoadingSpinner'
import { getDashboard, controlBot } from '../api'
import { t, getLanguage } from '../i18n'
import toast from 'react-hot-toast'

export default function Dashboard() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [botAction, setBotAction] = useState(null)
  const lang = getLanguage()

  const fetchDashboard = async () => {
    try {
      const result = await getDashboard()
      setData(result)
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در بارگذاری داشبورد' : 'Failed to load dashboard')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchDashboard()
    const interval = setInterval(fetchDashboard, 30000)
    return () => clearInterval(interval)
  }, [])

  const handleBotControl = async (action) => {
    setBotAction(action)
    try {
      await controlBot(action)
      toast.success(action === 'start'
        ? (lang === 'fa' ? 'ربات شروع شد' : 'Bot started')
        : (lang === 'fa' ? 'ربات متوقف شد' : 'Bot stopped')
      )
      fetchDashboard()
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در کنترل ربات' : 'Failed to control bot')
    } finally {
      setBotAction(null)
    }
  }

  if (loading) return <LoadingSpinner size="lg" text={lang === 'fa' ? 'در حال بارگذاری...' : 'Loading...'} />

  const chartData = [
    { name: lang === 'fa' ? 'شنبه' : 'Mon', posts: 2, views: 450 },
    { name: lang === 'fa' ? 'یکشنبه' : 'Tue', posts: 2, views: 520 },
    { name: lang === 'fa' ? 'دوشنبه' : 'Wed', posts: 2, views: 680 },
    { name: lang === 'fa' ? 'سه‌شنبه' : 'Thu', posts: 2, views: 590 },
    { name: lang === 'fa' ? 'چهارشنبه' : 'Fri', posts: 2, views: 720 },
    { name: lang === 'fa' ? 'پنجشنبه' : 'Sat', posts: 2, views: 810 },
    { name: lang === 'fa' ? 'جمعه' : 'Sun', posts: 2, views: 650 },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">{t('dashboard', lang)}</h1>
          <p className="text-gray-400 mt-1">
            {lang === 'fa' ? 'مانیتورینگ و کنترل ربات تلگرام' : 'Monitor and control your Telegram bot'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={() => fetchDashboard()} className="btn-secondary">
            <RefreshCw className="w-4 h-4" />
            {t('refresh', lang)}
          </button>
          {data?.bot_status === 'active' ? (
            <button
              onClick={() => handleBotControl('stop')}
              disabled={botAction}
              className="btn-danger"
            >
              <Pause className="w-4 h-4" />
              {t('stopBot', lang)}
            </button>
          ) : (
            <button
              onClick={() => handleBotControl('start')}
              disabled={botAction}
              className="btn-success"
            >
              <Play className="w-4 h-4" />
              {t('startBot', lang)}
            </button>
          )}
        </div>
      </div>

      {/* Status Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title={t('botStatus', lang)}
          value={data?.bot_status === 'active' ? t('active', lang) : t('inactive', lang)}
          icon={Bot}
          color={data?.bot_status === 'active' ? 'emerald' : 'red'}
        />
        <StatCard
          title={t('aiStatus', lang)}
          value={data?.ai_status === 'active' ? t('active', lang) : t('inactive', lang)}
          icon={Brain}
          color={data?.ai_status === 'active' ? 'emerald' : 'amber'}
        />
        <StatCard
          title={t('publishedPosts', lang)}
          value={data?.stats?.published_posts || 0}
          icon={FileText}
          color="primary"
          change={`+${data?.stats?.today_posts || 0} ${lang === 'fa' ? 'امروز' : 'today'}`}
          changeType="up"
        />
        <StatCard
          title={t('totalViews', lang)}
          value={data?.stats?.total_views?.toLocaleString() || '0'}
          icon={Eye}
          color="blue"
        />
      </div>

      {/* Main Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Chart */}
        <div className="lg:col-span-2 card">
          <h2 className="text-lg font-semibold text-white mb-4">{t('weeklyPerformance', lang)}</h2>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="colorViews" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
                <XAxis dataKey="name" stroke="#64748b" />
                <YAxis stroke="#64748b" />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#1e293b',
                    border: '1px solid #334155',
                    borderRadius: '12px',
                  }}
                />
                <Area
                  type="monotone"
                  dataKey="views"
                  stroke="#3b82f6"
                  fillOpacity={1}
                  fill="url(#colorViews)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Queue Status */}
        <div className="card space-y-4">
          <h2 className="text-lg font-semibold text-white">{t('queueStatus', lang)}</h2>

          <div className="space-y-3">
            <div className="flex items-center justify-between p-3 bg-dark-900/50 rounded-xl">
              <div className="flex items-center gap-3">
                <Clock className="w-5 h-5 text-amber-400" />
                <span className="text-gray-300">{t('scheduledPosts', lang)}</span>
              </div>
              <span className="text-white font-semibold">
                {data?.queue_status?.scheduled_posts || 0}
              </span>
            </div>

            <div className="flex items-center justify-between p-3 bg-dark-900/50 rounded-xl">
              <div className="flex items-center gap-3">
                <MessageSquare className="w-5 h-5 text-blue-400" />
                <span className="text-gray-300">{t('pendingComments', lang)}</span>
              </div>
              <span className="text-white font-semibold">
                {data?.queue_status?.pending_comments || 0}
              </span>
            </div>

            <div className="flex items-center justify-between p-3 bg-dark-900/50 rounded-xl">
              <div className="flex items-center gap-3">
                <AlertTriangle className="w-5 h-5 text-red-400" />
                <span className="text-gray-300">
                  {lang === 'fa' ? 'خطاها (۲۴ ساعت)' : 'Errors (24h)'}
                </span>
              </div>
              <span className="text-white font-semibold">
                {data?.errors_count || 0}
              </span>
            </div>
          </div>

          {/* Next Post */}
          {data?.next_post && (
            <div className="mt-4 p-4 bg-primary-600/10 border border-primary-500/30 rounded-xl">
              <div className="flex items-center gap-2 text-primary-400 mb-2">
                <Zap className="w-4 h-4" />
                <span className="text-sm font-medium">{t('nextPost', lang)}</span>
              </div>
              <p className="text-white font-medium">{data.next_post.title}</p>
              <p className="text-sm text-gray-400 mt-1">
                {new Date(data.next_post.scheduled_at).toLocaleString(lang === 'fa' ? 'fa-IR' : 'en-US')}
              </p>
            </div>
          )}
        </div>
      </div>

      {/* Bottom Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="stat-card text-center">
          <Heart className="w-8 h-8 text-red-400 mx-auto" />
          <p className="text-2xl font-bold text-white mt-2">
            {data?.stats?.total_reactions || 0}
          </p>
          <p className="text-sm text-gray-400">{t('totalReactions', lang)}</p>
        </div>
        <div className="stat-card text-center">
          <MessageSquare className="w-8 h-8 text-blue-400 mx-auto" />
          <p className="text-2xl font-bold text-white mt-2">
            {data?.stats?.total_comments || 0}
          </p>
          <p className="text-sm text-gray-400">{t('totalComments', lang)}</p>
        </div>
        <div className="stat-card text-center">
          <Activity className="w-8 h-8 text-emerald-400 mx-auto" />
          <p className="text-2xl font-bold text-white mt-2">
            {data?.stats?.fresh_news_today || 0}
          </p>
          <p className="text-sm text-gray-400">{t('freshNewsToday', lang)}</p>
        </div>
        <div className="stat-card text-center">
          <TrendingUp className="w-8 h-8 text-purple-400 mx-auto" />
          <p className="text-2xl font-bold text-white mt-2">
            {data?.stats?.today_posts || 0}
          </p>
          <p className="text-sm text-gray-400">{t('postsToday', lang)}</p>
        </div>
      </div>
    </div>
  )
}
