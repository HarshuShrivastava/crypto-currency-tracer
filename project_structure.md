# Cryptocurrency Tracker - Project Structure

```
crypto_tracker/
├── manage.py
├── requirements.txt
├── env/                    # Virtual environment
├── crypto_tracker/         # Django project directory
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── apps/
│   ├── __init__.py
│   ├── core/              # Core app for main functionality
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── serializers.py
│   │   └── tests.py
│   ├── api/               # API app for REST endpoints
│   │   ├── __init__.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   └── serializers.py
│   ├── blockchain/        # Blockchain integration
│   │   ├── __init__.py
│   │   ├── services.py
│   │   ├── utils.py
│   │   └── contracts.py
│   └── dashboard/         # Dashboard and UI
│       ├── __init__.py
│       ├── views.py
│       ├── urls.py
│       └── templates/
├── templates/             # Base templates
│   ├── base.html
│   ├── dashboard.html
│   └── components/
├── static/               # Static files
│   ├── css/
│   ├── js/
│   └── images/
├── media/                # User uploaded files
├── scripts/              # Utility scripts
│   ├── setup.py
│   └── seed_data.py
└── docs/                 # Documentation
    ├── api.md
    ├── setup.md
    └── user_guide.md
```