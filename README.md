# Telegram Channel Management System with AI

A production-ready, modular Telegram channel management system powered by AI. This system automates content creation, publishing, comment management, and analytics for Telegram channels.

## Features

### Content Management
- **AI-Powered Content Generation**: Automatically generate engaging posts using OpenAI, OpenRouter, or Gemini
- **News Integration**: Fetch and curate news from multiple RSS/API sources
- **Smart Scheduling**: Automated publishing with configurable schedules
- **Duplicate Prevention**: AI checks ensure no duplicate content

### Comment Management
- **AI Auto-Reply**: Intelligent, context-aware responses to comments
- **Sentiment Analysis**: Automatic sentiment and intent detection
- **Policy-Based Responses**: Custom rules for common questions

### Analytics & Insights
- **Post Performance**: Track views, reactions, comments, and engagement
- **Channel Growth**: Monitor subscriber growth and reach
- **AI-Generated Reports**: Weekly/monthly performance analysis

### Image Generation
- **AI Image Generation**: Create unique images for each post using DALL-E
- **Stock Image Fallback**: Unsplash/Pexels integration
- **Smart Prompt Creation**: AI generates optimal image prompts

### Admin Dashboard
- **Real-time Monitoring**: Bot status, AI health, queue status
- **Post Management**: Create, edit, publish, and schedule posts
- **Settings Control**: Configure all aspects of the system

## Tech Stack

### Backend
- **Python 3.13+**
- **Django 5.x** - Web framework
- **Django REST Framework** - API
- **PostgreSQL** - Database
- **Celery** - Task queue
- **Redis** - Message broker & cache

### Frontend
- **React 18** - UI framework
- **Tailwind CSS** - Styling
- **Recharts** - Charts & visualization
- **Vite** - Build tool

### AI Providers
- **OpenAI** - GPT-4, DALL-E 3
- **OpenRouter** - Multiple models
- **Google Gemini** - Text & image

### Telegram
- **python-telegram-bot** - Bot API wrapper
- **Telethon** - Advanced features

## Project Structure

```
bot/
├── backend/
│   ├── config/              # Django settings, URLs, Celery
│   ├── core/                # Shared models, views, tasks
│   ├── apps/
│   │   ├── ai/              # AI provider abstraction
│   │   │   └── providers/   # OpenAI, OpenRouter, Gemini
│   │   ├── analytics/       # Post & channel analytics
│   │   ├── comments/        # Comment management
│   │   ├── content/         # Posts & categories
│   │   ├── images/          # Image generation
│   │   ├── news/            # News sources & articles
│   │   ├── scheduler/       # Scheduling system
│   │   ├── telegram/        # Telegram bot integration
│   │   └── users/           # User management
│   ├── manage.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable UI components
│   │   ├── pages/           # Dashboard pages
│   │   ├── api.js           # API client
│   │   └── App.jsx          # Main app
│   ├── package.json
│   └── vite.config.js
└── README.md
```

## Installation

### Prerequisites
- Python 3.13+
- Node.js 18+
- PostgreSQL 14+
- Redis 7+

### 1. Clone & Setup Backend

```bash
# Navigate to project
cd bot/backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your settings

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Load initial data (optional)
python manage.py loaddata initial_data.json
```

### 2. Setup Frontend

```bash
cd bot/frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

### 3. Start Services

```bash
# Terminal 1: Django
cd backend
python manage.py runserver

# Terminal 2: Celery Worker
cd backend
celery -A config worker -l info

# Terminal 3: Celery Beat (Scheduler)
cd backend
celery -A config beat -l info

# Terminal 4: Redis (if not running)
redis-server
```

## Configuration

### Environment Variables (.env)

```env
# Django
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database
DB_NAME=telegram_bot_db
DB_USER=postgres
DB_PASSWORD=your-password
DB_HOST=localhost
DB_PORT=5432

# Redis
CELERY_BROKER_URL=redis://localhost:6379/0

# Telegram
BOT_TOKEN=your-bot-token
CHANNEL_ID=@your-channel

# AI Providers
OPENAI_API_KEY=your-openai-key
OPENROUTER_API_KEY=your-openrouter-key
GEMINI_API_KEY=your-gemini-key

# Content
DAILY_POST_COUNT=2
POST_TIMES=10:00,18:00
TIME_ZONE=Asia/Tehran
```

### Default News Sources

The system comes pre-configured with popular tech news sources:
- TechCrunch
- The Verge
- Ars Technica
- Hacker News
- TechCrunch AI
- And more...

## API Documentation

### Interactive Documentation
- **Swagger UI**: `http://localhost:8000/api/docs/`
- **ReDoc**: `http://localhost:8000/api/redoc/`

### Key Endpoints

#### Dashboard
- `GET /api/dashboard/` - Dashboard statistics
- `GET /api/health/` - System health check
- `GET /api/bot/status/` - Bot status
- `POST /api/bot/control/` - Start/stop bot

#### Posts
- `GET /api/content/posts/` - List posts
- `POST /api/content/posts/create/` - Create post
- `POST /api/content/generate/` - Generate with AI
- `POST /api/content/generate/from-news/` - Generate from news
- `POST /api/content/publish/` - Publish to Telegram

#### Comments
- `GET /api/comments/` - List comments
- `POST /api/comments/{id}/reply/` - AI reply
- `POST /api/comments/pending/` - Reply to all pending

#### AI
- `GET /api/ai/providers/` - List providers
- `GET /api/ai/health/` - Check provider health
- `GET /api/ai/usage/` - Usage logs

## Usage

### Creating Posts Manually

1. Navigate to Posts page
2. Click "Generate Post"
3. Enter a topic
4. AI will generate content and image
5. Review and publish

### Automated Content Pipeline

The system runs these tasks automatically:
1. **Hourly**: Fetch news from all sources
2. **Daily (8 AM)**: Generate posts from fresh news
3. **Every 5 min**: Check and publish scheduled posts
4. **Daily (11 PM)**: Update analytics

### Comment Management

1. Bot monitors channel comments
2. AI analyzes sentiment and intent
3. Generates contextual replies
4. Posts replies automatically

### Scheduling Posts

1. Create or generate a post
2. Click "Schedule"
3. Select date and time
4. System publishes automatically

## Testing

```bash
# Run all tests
cd backend
pytest

# Run with coverage
pytest --cov=apps --cov-report=html

# Run specific test
pytest apps/ai/tests.py
```

## Deployment

### Production Checklist

1. Set `DEBUG=False` in .env
2. Configure `ALLOWED_HOSTS`
3. Set up SSL/TLS
4. Configure PostgreSQL
5. Set up Redis
6. Configure Celery as systemd service
7. Set up nginx reverse proxy

### Docker (Optional)

```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f
```

## Architecture

### Design Patterns
- **Clean Architecture**: Separation of concerns
- **Repository Pattern**: Data access abstraction
- **Service Layer**: Business logic isolation
- **Provider Pattern**: AI provider abstraction

### Key Features
- **Type Hints**: Full Python type annotations
- **Logging**: Comprehensive logging system
- **Error Handling**: Graceful error recovery
- **Rate Limiting**: API rate protection
- **Input Validation**: Pydantic/Django validation

## Contributing

1. Fork the repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## License

MIT License - see LICENSE file

## Support

For issues and questions:
- Check documentation
- Open GitHub issue
- Contact support

---

**Built with AI assistance for efficient Telegram channel management**
