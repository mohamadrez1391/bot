import { TrendingUp, TrendingDown, Minus } from 'lucide-react'

export default function StatCard({ title, value, icon: Icon, change, changeType = 'neutral', color = 'primary' }) {
  const colors = {
    primary: 'from-primary-500/20 to-primary-600/10 border-primary-500/30',
    emerald: 'from-emerald-500/20 to-emerald-600/10 border-emerald-500/30',
    amber: 'from-amber-500/20 to-amber-600/10 border-amber-500/30',
    red: 'from-red-500/20 to-red-600/10 border-red-500/30',
    purple: 'from-purple-500/20 to-purple-600/10 border-purple-500/30',
    blue: 'from-blue-500/20 to-blue-600/10 border-blue-500/30',
  }

  const iconColors = {
    primary: 'text-primary-400',
    emerald: 'text-emerald-400',
    amber: 'text-amber-400',
    red: 'text-red-400',
    purple: 'text-purple-400',
    blue: 'text-blue-400',
  }

  return (
    <div className={`stat-card bg-gradient-to-br ${colors[color]}`}>
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-gray-400 font-medium">{title}</p>
          <p className="text-2xl font-bold text-white mt-1">{value}</p>
        </div>
        {Icon && (
          <div className={`p-2 rounded-xl bg-dark-800/50 ${iconColors[color]}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
      {change !== undefined && (
        <div className="mt-3 flex items-center gap-1">
          {changeType === 'up' && <TrendingUp className="w-4 h-4 text-emerald-400" />}
          {changeType === 'down' && <TrendingDown className="w-4 h-4 text-red-400" />}
          {changeType === 'neutral' && <Minus className="w-4 h-4 text-gray-400" />}
          <span className={`text-sm ${changeType === 'up' ? 'text-emerald-400' : changeType === 'down' ? 'text-red-400' : 'text-gray-400'}`}>
            {change}
          </span>
        </div>
      )}
    </div>
  )
}
