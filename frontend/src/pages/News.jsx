import { useState, useEffect } from 'react'
import { Newspaper, RefreshCw, ExternalLink, Check, Plus } from 'lucide-react'
import StatusBadge from '../components/StatusBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import { getNews, getNewsSources, fetchNews, createNewsSource } from '../api'
import toast from 'react-hot-toast'

export default function News() {
  const [articles, setArticles] = useState([])
  const [sources, setSources] = useState([])
  const [loading, setLoading] = useState(true)
  const [fetching, setFetching] = useState(false)
  const [showAddSource, setShowAddSource] = useState(false)
  const [newSource, setNewSource] = useState({ name: '', url: '', source_type: 'rss', category: 'technology' })

  const fetchData = async () => {
    try {
      const [articlesRes, sourcesRes] = await Promise.all([
        getNews({ is_used: 'false' }),
        getNewsSources(),
      ])
      setArticles(articlesRes.results || articlesRes)
      setSources(sourcesRes.results || sourcesRes)
    } catch (error) {
      toast.error('Failed to load news')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [])

  const handleFetchNews = async () => {
    setFetching(true)
    try {
      await fetchNews({})
      toast.success('News fetch started!')
      fetchData()
    } catch (error) {
      toast.error('Failed to fetch news')
    } finally {
      setFetching(false)
    }
  }

  const handleAddSource = async () => {
    try {
      await createNewsSource(newSource)
      toast.success('Source added!')
      setShowAddSource(false)
      setNewSource({ name: '', url: '', source_type: 'rss', category: 'technology' })
      fetchData()
    } catch (error) {
      toast.error('Failed to add source')
    }
  }

  if (loading) return <LoadingSpinner size="lg" text="Loading news..." />

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">News</h1>
          <p className="text-gray-400 mt-1">Manage news sources and articles</p>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={() => setShowAddSource(true)} className="btn-secondary">
            <Plus className="w-4 h-4" />
            Add Source
          </button>
          <button onClick={handleFetchNews} disabled={fetching} className="btn-primary">
            <RefreshCw className={`w-4 h-4 ${fetching ? 'animate-spin' : ''}`} />
            Fetch News
          </button>
        </div>
      </div>

      {/* Sources */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">News Sources ({sources.length})</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
          {sources.map((source) => (
            <div key={source.id} className="p-3 bg-dark-900/50 rounded-xl">
              <div className="flex items-center justify-between">
                <span className="font-medium text-white">{source.name}</span>
                <StatusBadge status={source.is_active ? 'active' : 'inactive'} />
              </div>
              <p className="text-sm text-gray-400 mt-1 capitalize">{source.category}</p>
              <p className="text-xs text-gray-500 mt-1">{source.article_count || 0} articles</p>
            </div>
          ))}
        </div>
      </div>

      {/* Articles */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4">Fresh Articles ({articles.length})</h2>
        {articles.length === 0 ? (
          <div className="text-center py-8">
            <Newspaper className="w-12 h-12 text-gray-600 mx-auto" />
            <p className="text-gray-400 mt-4">No fresh articles. Click "Fetch News" to get started.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {articles.map((article) => (
              <div key={article.id} className="flex items-start gap-4 p-4 bg-dark-900/50 rounded-xl hover:bg-dark-800/50 transition-colors">
                {article.image_url && (
                  <img src={article.image_url} alt="" className="w-20 h-20 rounded-lg object-cover" />
                )}
                <div className="flex-1 min-w-0">
                  <h3 className="font-medium text-white line-clamp-1">{article.title}</h3>
                  <p className="text-sm text-gray-400 line-clamp-2 mt-1">{article.summary}</p>
                  <div className="flex items-center gap-3 mt-2">
                    <span className="text-xs text-gray-500">{article.source_name}</span>
                    <StatusBadge status={article.category} size="sm" />
                    {article.is_used && <StatusBadge status="completed" size="sm" />}
                  </div>
                </div>
                <a href={article.url} target="_blank" rel="noopener noreferrer" className="text-primary-400 hover:text-primary-300">
                  <ExternalLink className="w-5 h-5" />
                </a>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Add Source Modal */}
      {showAddSource && (
        <div className="fixed inset-0 bg-black/50 backdrop-blur-sm flex items-center justify-center z-50">
          <div className="card w-full max-w-md mx-4">
            <h2 className="text-xl font-bold text-white mb-4">Add News Source</h2>
            <div className="space-y-4">
              <input
                type="text"
                value={newSource.name}
                onChange={(e) => setNewSource({ ...newSource, name: e.target.value })}
                placeholder="Source name"
                className="input-field w-full"
              />
              <input
                type="url"
                value={newSource.url}
                onChange={(e) => setNewSource({ ...newSource, url: e.target.value })}
                placeholder="RSS Feed URL or API endpoint"
                className="input-field w-full"
              />
              <select
                value={newSource.category}
                onChange={(e) => setNewSource({ ...newSource, category: e.target.value })}
                className="input-field w-full"
              >
                <option value="technology">Technology</option>
                <option value="ai">AI</option>
                <option value="programming">Programming</option>
                <option value="django">Django</option>
                <option value="python">Python</option>
                <option value="react">React</option>
                <option value="security">Security</option>
              </select>
              <div className="flex gap-3">
                <button onClick={() => setShowAddSource(false)} className="btn-secondary flex-1">Cancel</button>
                <button onClick={handleAddSource} className="btn-primary flex-1">Add Source</button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
