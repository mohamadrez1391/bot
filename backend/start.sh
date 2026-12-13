#!/bin/bash
echo "========================================"
echo " Telegram Bot - Starting All Services"
echo "========================================"

# Activate virtual environment if exists
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Run migrations
echo ""
echo "[1/3] Running database migrations..."
python manage.py migrate --run-syncdb

# Create superuser
echo ""
echo "[2/3] Creating admin user..."
python manage.py shell -c "
from django.contrib.auth.models import User
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print('Admin user created: admin / admin123')
else:
    print('Admin user already exists')
"

# Start Django in background
echo ""
echo "[3/3] Starting services..."
echo ""
echo "========================================"
echo " Services Started!"
echo "========================================"
echo " Dashboard: http://localhost:8000"
echo " Admin:     http://localhost:8000/admin"
echo " Login:     admin / admin123"
echo "========================================"
echo ""

# Start Django server in background
python manage.py runserver 0.0.0.0:8000 &
DJANGO_PID=$!

# Start bot scheduler
python run_bot.py

# Cleanup on exit
kill $DJANGO_PID 2>/dev/null
