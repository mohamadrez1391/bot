import { useState, useEffect } from 'react'
import { Settings as SettingsIcon, Save, Globe, Shield, Bell, Clock, Hash, MessageSquare } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import { getSettings, updateSettings } from '../api'
import { t, getLanguage } from '../i18n'
import toast from 'react-hot-toast'

export default function Settings() {
  const [settings, setSettings] = useState(null)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const lang = getLanguage()

  const fetchSettings = async () => {
    try {
      const result = await getSettings()
      setSettings(result)
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در بارگذاری تنظیمات' : 'Failed to load settings')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchSettings()
  }, [])

  const handleSave = async () => {
    setSaving(true)
    try {
      await updateSettings(settings)
      toast.success(lang === 'fa' ? 'تنظیمات ذخیره شد' : 'Settings saved!')
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در ذخیره' : 'Failed to save')
    } finally {
      setSaving(false)
    }
  }

  if (loading) return <LoadingSpinner size="lg" text={lang === 'fa' ? 'در حال بارگذاری...' : 'Loading...'} />

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">{t('settings', lang)}</h1>
          <p className="text-gray-400 mt-1">
            {lang === 'fa' ? 'تنظیمات ربات و هوش مصنوعی' : 'Configure your bot and AI settings'}
          </p>
        </div>
        <button onClick={handleSave} disabled={saving} className="btn-primary">
          <Save className="w-4 h-4" />
          {saving ? (lang === 'fa' ? 'در حال ذخیره...' : 'Saving...') : t('saveChanges', lang)}
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Post Count & Time Settings */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Hash className="w-5 h-5" />
            {lang === 'fa' ? 'تنظیمات پست' : 'Post Settings'}
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                {t('dailyPosts', lang)}
              </label>
              <input
                type="number"
                value={settings?.daily_post_count || 2}
                onChange={(e) => setSettings({ ...settings, daily_post_count: parseInt(e.target.value) })}
                className="input-field w-full"
                min="1"
                max="10"
              />
              <p className="text-xs text-gray-500 mt-1">
                {lang === 'fa' ? 'تعداد پست روزانه (1-10)' : 'Number of daily posts (1-10)'}
              </p>
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1">
                {lang === 'fa' ? 'زمان انتشار' : 'Publish Times'}
              </label>
              <input
                type="text"
                value={settings?.post_times?.join(', ') || '10:00, 18:00'}
                onChange={(e) => setSettings({ ...settings, post_times: e.target.value.split(',').map(t => t.trim()) })}
                className="input-field w-full"
                placeholder="10:00, 18:00"
              />
              <p className="text-xs text-gray-500 mt-1">
                {lang === 'fa' ? 'ساعت‌های انتشار با کاما جدا شوند' : 'Publish times separated by comma'}
              </p>
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1">
                {t('postTone', lang)}
              </label>
              <select
                value={settings?.tone || 'professional'}
                onChange={(e) => setSettings({ ...settings, tone: e.target.value })}
                className="input-field w-full"
              >
                <option value="professional">{t('professional', lang)}</option>
                <option value="casual">{t('casual', lang)}</option>
                <option value="informative">{t('informative', lang)}</option>
                <option value="engaging">{t('engaging', lang)}</option>
              </select>
            </div>

            <div>
              <label className="block text-sm text-gray-400 mb-1">
                {t('language', lang)}
              </label>
              <select
                value={settings?.language || 'en'}
                onChange={(e) => setSettings({ ...settings, language: e.target.value })}
                className="input-field w-full"
              >
                <option value="en">English</option>
                <option value="fa">فارسی</option>
                <option value="ar">العربیه</option>
              </select>
            </div>
          </div>
        </div>

        {/* AI Settings */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <SettingsIcon className="w-5 h-5" />
            {t('aiProviderSettings', lang)}
          </h2>
          <div className="space-y-4">
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                {t('textAIProvider', lang)}
              </label>
              <select
                value={settings?.ai_provider || 'openrouter'}
                onChange={(e) => setSettings({ ...settings, ai_provider: e.target.value })}
                className="input-field w-full"
              >
                <option value="openai">OpenAI</option>
                <option value="openrouter">OpenRouter</option>
                <option value="gemini">Gemini</option>
              </select>
            </div>
            <div>
              <label className="block text-sm text-gray-400 mb-1">
                {t('imageAIProvider', lang)}
              </label>
              <select
                value={settings?.image_provider || 'openai'}
                onChange={(e) => setSettings({ ...settings, image_provider: e.target.value })}
                className="input-field w-full"
              >
                <option value="openai">OpenAI DALL-E</option>
                <option value="stability">Stability AI</option>
              </select>
            </div>
          </div>
        </div>

        {/* Categories */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Bell className="w-5 h-5" />
            {t('categories', lang)}
          </h2>
          <div className="flex flex-wrap gap-2">
            {[
              { key: 'technology', fa: 'تکنولوژی' },
              { key: 'ai', fa: 'هوش مصنوعی' },
              { key: 'programming', fa: 'برنامه‌نویسی' },
              { key: 'django', fa: 'جنگو' },
              { key: 'python', fa: 'پایتون' },
              { key: 'react', fa: 'ری‌اکت' },
              { key: 'security', fa: 'امنیت' },
              { key: 'gaming', fa: 'گیمینگ' },
              { key: 'startup', fa: 'استارتاپ' },
              { key: 'tools', fa: 'ابزارها' },
              { key: 'fastapi', fa: 'فست‌اپی' },
            ].map((cat) => (
              <button
                key={cat.key}
                onClick={() => {
                  const cats = settings?.categories || []
                  const newCats = cats.includes(cat.key)
                    ? cats.filter(c => c !== cat.key)
                    : [...cats, cat.key]
                  setSettings({ ...settings, categories: newCats })
                }}
                className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
                  settings?.categories?.includes(cat.key)
                    ? 'bg-primary-600 text-white'
                    : 'bg-dark-700 text-gray-400 hover:text-white'
                }`}
              >
                {lang === 'fa' ? cat.fa : cat.key}
              </button>
            ))}
          </div>
        </div>

        {/* Automation */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Shield className="w-5 h-5" />
            {lang === 'fa' ? 'خودکارسازی' : 'Automation'}
          </h2>
          <div className="space-y-4">
            <div className="flex items-center justify-between p-3 bg-dark-900/50 rounded-xl">
              <div>
                <p className="text-white font-medium">{t('autoPublish', lang)}</p>
                <p className="text-sm text-gray-400">
                  {lang === 'fa' ? 'انتشار خودکار پست‌های زمان‌بندی شده' : 'Automatically publish scheduled posts'}
                </p>
              </div>
              <button
                onClick={() => setSettings({ ...settings, auto_publish: !settings?.auto_publish })}
                className={`w-12 h-6 rounded-full transition-colors ${
                  settings?.auto_publish ? 'bg-primary-600' : 'bg-dark-600'
                }`}
              >
                <div className={`w-5 h-5 rounded-full bg-white transform transition-transform ${
                  settings?.auto_publish ? 'translate-x-6' : 'translate-x-0.5'
                }`} />
              </button>
            </div>
            <div className="flex items-center justify-between p-3 bg-dark-900/50 rounded-xl">
              <div>
                <p className="text-white font-medium">{t('autoReplyComments', lang)}</p>
                <p className="text-sm text-gray-400">
                  {lang === 'fa' ? 'پاسخ خودکار AI به کامنت‌ها' : 'Use AI to reply to comments'}
                </p>
              </div>
              <button
                onClick={() => setSettings({ ...settings, auto_reply_comments: !settings?.auto_reply_comments })}
                className={`w-12 h-6 rounded-full transition-colors ${
                  settings?.auto_reply_comments ? 'bg-primary-600' : 'bg-dark-600'
                }`}
              >
                <div className={`w-5 h-5 rounded-full bg-white transform transition-transform ${
                  settings?.auto_reply_comments ? 'translate-x-6' : 'translate-x-0.5'
                }`} />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
