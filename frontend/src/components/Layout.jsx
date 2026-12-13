import { useState } from 'react'
import { Outlet, NavLink, useLocation } from 'react-router-dom'
import {
  LayoutDashboard, FileText, MessageSquare, BarChart3,
  Clock, Newspaper, Brain, Settings, Bot, Menu, X,
  ChevronRight, Zap, Globe
} from 'lucide-react'
import { t, getLanguage, setLanguage } from '../i18n'

const navItems = [
  { path: '/', labelKey: 'dashboard', icon: LayoutDashboard },
  { path: '/posts', labelKey: 'posts', icon: FileText },
  { path: '/comments', labelKey: 'comments', icon: MessageSquare },
  { path: '/analytics', labelKey: 'analytics', icon: BarChart3 },
  { path: '/scheduler', labelKey: 'scheduler', icon: Clock },
  { path: '/news', labelKey: 'news', icon: Newspaper },
  { path: '/ai', labelKey: 'aiControl', icon: Brain },
  { path: '/settings', labelKey: 'settings', icon: Settings },
]

export default function Layout() {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [lang, setLang] = useState(getLanguage())
  const location = useLocation()

  const toggleLanguage = () => {
    const newLang = lang === 'en' ? 'fa' : 'en'
    setLang(newLang)
    setLanguage(newLang)
    window.location.reload()
  }

  return (
    <div className={`flex h-screen overflow-hidden ${lang === 'fa' ? 'rtl' : 'ltr'}`}>
      {/* Sidebar */}
      <aside className={`
        ${sidebarOpen ? 'w-64' : 'w-20'}
        bg-dark-900/80 backdrop-blur-xl border-r border-dark-700/50
        transition-all duration-300 flex flex-col
      `}>
        {/* Logo */}
        <div className="p-4 border-b border-dark-700/50">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center">
              <Bot className="w-6 h-6 text-white" />
            </div>
            {sidebarOpen && (
              <div className="overflow-hidden">
                <h1 className="font-bold text-lg text-white">TG Bot</h1>
                <p className="text-xs text-gray-400">{lang === 'fa' ? 'پنل مدیریت' : 'Management Panel'}</p>
              </div>
            )}
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path
            return (
              <NavLink
                key={item.path}
                to={item.path}
                className={`
                  flex items-center gap-3 px-3 py-2.5 rounded-xl
                  transition-all duration-200 group
                  ${isActive
                    ? 'bg-primary-600/20 text-primary-400 border border-primary-500/30'
                    : 'text-gray-400 hover:bg-dark-700/50 hover:text-gray-200 border border-transparent'
                  }
                `}
              >
                <item.icon className={`w-5 h-5 ${isActive ? 'text-primary-400' : 'text-gray-500 group-hover:text-gray-300'}`} />
                {sidebarOpen && (
                  <>
                    <span className="flex-1 font-medium">{t(item.labelKey, lang)}</span>
                    {isActive && <ChevronRight className="w-4 h-4 text-primary-400" />}
                  </>
                )}
              </NavLink>
            )
          })}
        </nav>

        {/* Language Toggle */}
        <div className="p-3 border-t border-dark-700/50">
          <button
            onClick={toggleLanguage}
            className="w-full flex items-center gap-2 px-3 py-2 rounded-xl bg-dark-800/50 hover:bg-dark-700/50 transition-colors"
          >
            <Globe className="w-5 h-5 text-primary-400" />
            {sidebarOpen && (
              <span className="text-sm text-gray-300">{lang === 'fa' ? 'English' : 'فارسی'}</span>
            )}
          </button>
        </div>

        {/* Bot Status */}
        {sidebarOpen && (
          <div className="p-4 border-t border-dark-700/50">
            <div className="bg-dark-800/50 rounded-xl p-3">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                <span className="text-xs text-gray-400">{lang === 'fa' ? 'ربات فعال' : 'Bot Active'}</span>
              </div>
              <div className="mt-2 flex items-center gap-1 text-xs text-gray-500">
                <Zap className="w-3 h-3" />
                <span>AI: OpenRouter</span>
              </div>
            </div>
          </div>
        )}

        {/* Toggle Button */}
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="p-4 border-t border-dark-700/50 hover:bg-dark-800/50 transition-colors"
        >
          {sidebarOpen ? <X className="w-5 h-5 text-gray-400" /> : <Menu className="w-5 h-5 text-gray-400" />}
        </button>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-y-auto bg-dark-950">
        <div className="p-6">
          <Outlet />
        </div>
      </main>
    </div>
  )
}
