import { useState, useEffect } from 'react'
import { MessageSquare, CheckCircle, Clock, Send, RefreshCw } from 'lucide-react'
import StatusBadge from '../components/StatusBadge'
import LoadingSpinner from '../components/LoadingSpinner'
import { getComments, replyToComment, getPendingComments, replyToAllPending, getCommentStats } from '../api'
import toast from 'react-hot-toast'

export default function Comments() {
  const [comments, setComments] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')
  const [replying, setReplying] = useState(null)

  const fetchData = async () => {
    try {
      const [commentsRes, statsRes] = await Promise.all([
        getComments(filter !== 'all' ? { is_replied: filter === 'replied' } : {}),
        getCommentStats(),
      ])
      setComments(commentsRes.results || commentsRes)
      setStats(statsRes)
    } catch (error) {
      toast.error('Failed to load comments')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
  }, [filter])

  const handleReply = async (commentId) => {
    setReplying(commentId)
    try {
      await replyToComment(commentId)
      toast.success('Reply sent!')
      fetchData()
    } catch (error) {
      toast.error('Failed to send reply')
    } finally {
      setReplying(null)
    }
  }

  const handleReplyAll = async () => {
    try {
      const result = await replyToAllPending()
      toast.success(`Replied to ${result.replied_count} comments`)
      fetchData()
    } catch (error) {
      toast.error('Failed to reply to comments')
    }
  }

  if (loading) return <LoadingSpinner size="lg" text="Loading comments..." />

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Comments</h1>
          <p className="text-gray-400 mt-1">Manage AI-powered comment replies</p>
        </div>
        <div className="flex items-center gap-3">
          <button onClick={handleReplyAll} className="btn-success">
            <Send className="w-4 h-4" />
            Reply to All Pending
          </button>
        </div>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="stat-card text-center">
            <p className="text-2xl font-bold text-white">{stats.total_comments}</p>
            <p className="text-sm text-gray-400">Total</p>
          </div>
          <div className="stat-card text-center">
            <p className="text-2xl font-bold text-amber-400">{stats.pending_replies}</p>
            <p className="text-sm text-gray-400">Pending</p>
          </div>
          <div className="stat-card text-center">
            <p className="text-2xl font-bold text-emerald-400">{stats.replied_comments}</p>
            <p className="text-sm text-gray-400">Replied</p>
          </div>
          <div className="stat-card text-center">
            <p className="text-2xl font-bold text-blue-400">
              {stats.total_comments > 0
                ? Math.round((stats.replied_comments / stats.total_comments) * 100)
                : 0}%
            </p>
            <p className="text-sm text-gray-400">Response Rate</p>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="flex items-center gap-2">
        {['all', 'pending', 'replied'].map((f) => (
          <button
            key={f}
            onClick={() => setFilter(f)}
            className={`px-4 py-2 rounded-xl text-sm font-medium transition-all ${
              filter === f
                ? 'bg-primary-600 text-white'
                : 'bg-dark-800 text-gray-400 hover:text-white'
            }`}
          >
            {f.charAt(0).toUpperCase() + f.slice(1)}
          </button>
        ))}
      </div>

      {/* Comments List */}
      {comments.length === 0 ? (
        <div className="card text-center py-12">
          <MessageSquare className="w-12 h-12 text-gray-600 mx-auto" />
          <p className="text-gray-400 mt-4">No comments found</p>
        </div>
      ) : (
        <div className="space-y-3">
          {comments.map((comment) => (
            <div key={comment.id} className="card">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center gap-3 mb-2">
                    <span className="font-medium text-white">@{comment.username}</span>
                    <StatusBadge status={comment.is_replied ? 'replied' : 'pending'} />
                    {comment.sentiment && <StatusBadge status={comment.sentiment} />}
                    <span className="text-xs text-gray-500">
                      {new Date(comment.created_at).toLocaleString()}
                    </span>
                  </div>
                  <p className="text-gray-300">{comment.text}</p>

                  {/* Reply */}
                  {comment.is_replied && comment.reply_text && (
                    <div className="mt-3 p-3 bg-dark-900/50 rounded-xl border-l-2 border-primary-500">
                      <p className="text-sm text-gray-400 mb-1">AI Reply:</p>
                      <p className="text-gray-200">{comment.reply_text}</p>
                    </div>
                  )}
                </div>

                {!comment.is_replied && (
                  <button
                    onClick={() => handleReply(comment.id)}
                    disabled={replying === comment.id}
                    className="btn-primary ml-4"
                  >
                    {replying === comment.id ? (
                      <RefreshCw className="w-4 h-4 animate-spin" />
                    ) : (
                      <Send className="w-4 h-4" />
                    )}
                    Reply
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
