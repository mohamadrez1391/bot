export default function StatusBadge({ status, size = 'sm' }) {
  const sizes = {
    sm: 'px-2 py-0.5 text-xs',
    md: 'px-3 py-1 text-sm',
    lg: 'px-4 py-1.5 text-base',
  }

  const statusStyles = {
    active: 'status-active',
    inactive: 'status-inactive',
    pending: 'status-pending',
    published: 'status-active',
    draft: 'status-pending',
    failed: 'status-inactive',
    scheduled: 'bg-blue-500/20 text-blue-400 border border-blue-500/30',
    completed: 'status-active',
    cancelled: 'status-inactive',
    positive: 'status-active',
    negative: 'status-inactive',
    neutral: 'bg-gray-500/20 text-gray-400 border border-gray-500/30',
  }

  return (
    <span className={`
      inline-flex items-center rounded-full font-medium
      ${sizes[size]}
      ${statusStyles[status] || statusStyles.neutral}
    `}>
      {status}
    </span>
  )
}
