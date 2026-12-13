import { useState, useEffect } from 'react'
import { Plus, Send, Eye, Trash2, Sparkles, Newspaper, Clock, Calendar } from 'lucide-react'
import StatusBadge from '../components/StatusBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import { getPosts, generatePost, generateFromNews, publishPost, deletePost } from '../api'
import { t, getLanguage } from '../i18n'
import toast from 'react-hot-toast'

export default function Posts() {
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')
  const [showGenerateModal, setShowGenerateModal] = useState(false)
  const [showScheduleModal, setShowScheduleModal] = useState(false)
  const [selectedPost, setSelectedPost] = useState(null)
  const [generateTopic, setGenerateTopic] = useState('')
  const [generating, setGenerating] = useState(false)
  const [scheduleTime, setScheduleTime] = useState('')
  const lang = getLanguage()

  const fetchPosts = async () => {
    try {
      const params = filter !== 'all' ? { status: filter } : {}
      const result = await getPosts(params)
      setPosts(result.results || result)
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در بارگذاری پست‌ها' : 'Failed to load posts')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchPosts()
  }, [filter])

  const handleGenerate = async () => {
    if (!generateTopic.trim()) return
    setGenerating(true)
    try {
      await generatePost({ topic: generateTopic, with_image: true })
      toast.success(lang === 'fa' ? 'پست با موفقیت تولید شد!' : 'Post generated successfully!')
      setShowGenerateModal(false)
      setGenerateTopic('')
      fetchPosts()
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در تولید پست' : 'Failed to generate post')
    } finally {
      setGenerating(false)
    }
  }

  const handleGenerateFromNews = async () => {
    setGenerating(true)
    try {
      await generateFromNews({})
      toast.success(lang === 'fa' ? 'پست از اخبار تولید شد!' : 'Post generated from news!')
      fetchPosts()
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در تولید از اخبار' : 'Failed to generate from news')
    } finally {
      setGenerating(false)
    }
  }

  const handlePublish = async (postId) => {
    try {
      await publishPost({ post_id: postId })
      toast.success(lang === 'fa' ? 'پست منتشر شد!' : 'Post published!')
      fetchPosts()
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در انتشار' : 'Failed to publish')
    }
  }

  const handleSchedule = async () => {
    if (!selectedPost || !scheduleTime) return
    try {
      await publishPost({ post_id: selectedPost.id, scheduled_at: scheduleTime })
      toast.success(lang === 'fa' ? 'پست زمان‌بندی شد!' : 'Post scheduled!')
      setShowScheduleModal(false)
      setSelectedPost(null)
      setScheduleTime('')
      fetchPosts()
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در زمان‌بندی' : 'Failed to schedule')
    }
  }

  const handleDelete = async (postId) => {
    if (!confirm(lang === 'fa' ? 'این پست حذف شود?' : 'Delete this post?')) return
    try {
      await deletePost(postId)
      toast.success(lang === 'fa' ? 'پست حذف شد' : 'Post deleted')
      fetchPosts()
    } catch (error) {
      toast.error(lang === 'fa' ? 'خطا در حذف' : 'Failed to delete')
    }
  }

  if (loading) return <LoadingSpinner size="lg" text={lang === 'fa' ? 'در حال بارگذاری...' : 'Loading...'} />

  const filters = [
    { key: 'all', label: t('all', lang) },
    { key: 'draft', label: t('draft', lang) },
    { key: 'scheduled', label: t('scheduled', lang) },
    { key: 'published', label: t('published', lang) },
    { key: 'failed', label: t('failed', lang) },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">{t('posts', lang)}</h1>
          <p className="text-gray-400 mt-1">
            {lang === 'fa' ? 'مدیریت پست‌های کانال تلگرام' : 'Manage your Telegram channel posts'}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={handleGenerateFromNews} disabled={generating} className="btn-secondary">
            <Newspaper className="w-4 h-4" />
            {t('generateFromNews', lang)}
          </button>
          <button onClick={() => setShowGenerateModal(true)} className="btn-primary">
            <Sparkles className="w-4 h-4" />
            {t('generatePost', lang)}
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-2">
        {filters.map((f) => (
          <button
            key={f.key}
            onClick={() => setFilter(f.key)}
            className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
              filter === f.key
                ? 'bg-primary-600 text-white'
                : 'bg-dark-800 text-gray-400 hover:text-white'
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      {/* Posts Grid */}
      {posts.length === 0 ? (
        <div className="card text-center py-12">
          <FileText className="w-12 h-12 text-gray-600 mx-auto" />
          <p className="text-gray-400 mt-4">{lang === 'fa' ? 'پستی یافت نشد' : 'No posts found'}</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {posts.map((post) => (
            <div key={post.id} className="card hover:border-primary-500/30 transition-all">
              {post.image_url && (
                <img
                  src={post.image_url}
                  alt={post.title}
                  className="w-full h-40 object-cover rounded-xl mb-4"
                />
              )}
              <div className="space-y-3">
                <div className="flex items-start justify-between">
                  <h3 className="font-semibold text-white line-clamp-2">{post.title}</h3>
                  <StatusBadge status={post.status} />
                </div>
                <p className="text-sm text-gray-400 line-clamp-2">{post.summary || post.content}</p>
                <div className="flex items-center gap-2 text-xs text-gray-500">
                  <span>{post.category_name || (lang === 'fa' ? 'دسته‌بندی نشده' : 'Uncategorized')}</span>
                  {post.quality_score && (
                    <span className="text-primary-400">
                      {lang === 'fa' ? 'امتیاز' : 'Score'}: {post.quality_score}
                    </span>
                  )}
                </div>
                <div className="flex items-center gap-2 pt-2 border-t border-dark-700/50">
                  {post.status === 'draft' && (
                    <>
                      <button onClick={() => handlePublish(post.id)} className="btn-primary flex-1 text-sm py-2">
                        <Send className="w-4 h-4" /> {t('publish', lang)}
                      </button>
                      <button
                        onClick={() => {
                          setSelectedPost(post)
                          setShowScheduleModal(true)
                        }}
                        className="btn-secondary p-2"
                        title={t('schedule', lang)}
                      >
                        <Clock className="w-4 h-4" />
                      </button>
                    </>
                  )}
                  <button className="btn-secondary p-2">
                    <Eye className="w-4 h-4" />
                  </button>
                  <button onClick={() => handleDelete(post.id)} className="btn-danger p-2">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Generate Modal */}
      {showGenerateModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="card w-full max-w-md mx-4">
            <h2 className="text-xl font-bold text-white mb-4">{t('generatePost', lang)}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">{t('topic', lang)}</label>
                <input
                  type="text"
                  value={generateTopic}
                  onChange={(e) => setGenerateTopic(e.target.value)}
                  placeholder={t('enterTopic', lang)}
                  className="input-field w-full"
                />
              </div>
              <div className="flex gap-3">
                <button onClick={() => setShowGenerateModal(false)} className="btn-secondary flex-1">
                  {t('cancel', lang)}
                </button>
                <button onClick={handleGenerate} disabled={generating} className="btn-primary flex-1">
                  <Sparkles className="w-4 h-4" />
                  {generating ? t('generating', lang) : t('generatePost', lang)}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Schedule Modal */}
      {showScheduleModal && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="card w-full max-w-md mx-4">
            <h2 className="text-xl font-bold text-white mb-4">{t('schedule', lang)}</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm text-gray-400 mb-1">
                  {lang === 'fa' ? 'زمان انتشار' : 'Publish Time'}
                </label>
                <input
                  type="datetime-local"
                  value={scheduleTime}
                  onChange={(e) => setScheduleTime(e.target.value)}
                  className="input-field w-full"
                />
              </div>
              <div className="flex gap-3">
                <button onClick={() => setShowScheduleModal(false)} className="btn-secondary flex-1">
                  {t('cancel', lang)}
                </button>
                <button onClick={handleSchedule} className="btn-primary flex-1">
                  <Calendar className="w-4 h-4" />
                  {t('schedule', lang)}
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
