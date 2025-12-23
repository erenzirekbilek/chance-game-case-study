# 🎰 Chance Game - Backend README

---

## 📋 Kurulum

### 1. Sanal Ortam Oluştur
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# veya
venv\Scripts\activate  # Windows
```

### 2. Bağımlılıkları Yükle
```bash
pip install -r requirements.txt
```

### 3. Veritabanı Migrationları
```bash
python manage.py migrate
```

### 4. Superuser Oluştur
```bash
python manage.py createsuperuser
# Username: admin
# Password: (belirle)
```

### 5. Backend Başlat (WebSocket İçin)
```bash
python -m daphne -b 127.0.0.1 -p 8000 chance_game_backend.asgi:application

 games.routing.py yüklendi!
✅ websocket_urlpatterns: [<URLPattern '^ws/game/(?P<room_id>[\w-]+)/$'>]
2025-12-23 10:58:25,967 INFO     Starting server at tcp:port=8000:interface=127.0.0.1
2025-12-23 10:58:25,969 INFO     HTTP/2 support not enabled (install the http2 and tls Twisted extras)
2025-12-23 10:58:25,970 INFO     Configuring endpoint tcp:port=8000:interface=127.0.0.1
2025-12-23 10:58:25,971 INFO     Listening on TCP address 127.0.0.1:8000
çıktısı alınmalıdır.
# http://127.0.0.1:8000 açılır
# WebSocket: ws://127.0.0.1:8000/ws/game/{room_id}/?token={jwt_token}
```

**Not:** `python manage.py runserver` kullanma, WebSocket çalışmaz. Daphne gerekli!

### 6. Admin Panel
```bash
# http://127.0.0.1:8000/admin
# Üstte oluşturduğun superuser ile giriş yap
```

---

## 🏗️ Mimari Yaklaşım

### Veri Akışı

```
┌──────────────────┐
│  React Frontend  │
└────────┬─────────┘
         │
    ┌────┴──────┬────────────┐
    │            │            │
  REST API   REST API    WebSocket
    │            │            │
 /api/users  /api/games  /ws/game/
    │            │            │
    └────────┬───┴────────┬───┘
             │            │
        ┌────▼────────────▼────┐
        │   Django Backend     │
        │   + Django Channels  │
        ├────────────────────┤
        │ games/             │
        │ ├── views.py       │
        │ ├── models.py      │
        │ ├── serializers.py │
        │ └── consumers.py   │
        └────┬───────────────┘
             │
        ┌────▼──────────────┐
        │   SQLite / PG     │
        │                   │
        │ - Users           │
        │ - Rooms           │
        │ - Games           │
        │ - BetLevels       │
        │ - Transactions    │
        └───────────────────┘
```

### Directory Structure

```
CHANCE_GAME_BACKEND/
│
├── chance_game/              # Project settings
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/                     # Shared utilities
│   ├── __pycache__/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── permissions.py
│   ├── tests.py
│   ├── views.py
│   └── migrations/
│
├── games/                    # Game logic app
│   ├── __pycache__/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── consumers.py          # WebSocket handlers
│   ├── models.py             # Game, Room, BetLevel
│   ├── permissions.py
│   ├── routing.py
│   ├── serializers.py        # Game serializers
│   ├── tests.py
│   ├── urls.py
│   └── views.py              # Game API views
│
├── users/                    # User & Auth app
│   ├── __pycache__/
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py             # User model
│   ├── permissions.py
│   ├── serializers.py        # User serializers
│   ├── tests.py
│   ├── urls.py
│   └── views.py              # Auth views (login, signup)
│
├── manage.py
├── requirements.txt
└── db.sqlite3
```

### Database Schema

```
Users
├── id (PK)
├── username (unique)
├── email
├── password (hashed)
├── coin/balance
└── role (user, admin)

Rooms
├── id (PK)
├── name
├── creator (FK → User)
├── max_players
├── bet_level (FK → BetLevel)
├── status (waiting, playing, finished)
└── created_at

Games
├── id (PK)
├── room (FK → Room)
├── secret_number
├── winner (FK → User)
├── prize
└── created_at

BetLevels
├── id (PK)
├── level_name
├── min_bet
├── max_bet
└── multiplier

Transactions
├── id (PK)
├── user (FK → User)
├── game (FK → Game)
├── amount (+/-)
└── created_at
```

---

## 📐 Varsayımlar

### API Response Format

```javascript
// Başarılı response
{
  "id": 1,
  "username": "oyuncu1",
  "email": "oyuncu1@mail.com",
  "coin": 1000,
  "role": "user"
}

// Hata response
{
  "error": "Kullanıcı adı zaten alınmış"
}
// veya
{
  "detail": "Yetkilendirme başarısız"
}
```

### Authentication

- JWT (JSON Web Token) kullanılıyor
- Token almak: `POST /api/users/login/`
- Request'lere ekle: `Authorization: Bearer {token}`
- Geçersiz token: `401 Unauthorized`

### CORS Configuration

```python
# settings.py
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

CORS_ALLOW_CREDENTIALS = True
```

### WebSocket Bağlantı

```
ws://127.0.0.1:8000/ws/game/{room_id}/?token={jwt_token}

Mesaj Yapısı:
{
  "type": "guess",
  "guess": 50,
  "user_id": 1
}
```

### Game Logic Varsayımları

- Gizli sayı: 1-100 arası random
- Kazanan: Sayıyı tutturan ilk oyuncu
- Ödül: Kazanan → +bet_level.prize, Kaybeden → -bet_level.prize/2
- Turn: İlk oyuncu başlar, yanlış tahminde diğerine geçer

---

## ⚠️ Bilerek Yapılmayanlar

### 1. Celery (Async Tasks)

**Neden Eklemedim:**
- MVP'de background task yok (email, notifications vb)
- Real-time WebSocket game mevcut
- Complexity ve Redis dependency

**Proje Devamında Eklicem:**
- Email notifications gerektiğinde
- Scheduled tasks (cleanup, reports)
- Heavy computation background'da

**Kurulum:**
```bash
pip install celery redis
```

---

### 2. Caching (Redis)

**Neden Eklemedim:**
- MVP'de database queries az
- SQLite performansı yeterli
- Redis infrastructure overhead

**Proje Devamında Eklicem:**
- Bet levels sık sık sorgulandığında
- Room list'i cache etmek istediğinde
- Performance > 500ms olduğunda

**Kurulum:**
```bash
pip install django-redis
# Redis server gerekli
```

---

### 3. API Rate Limiting

**Neden Eklemedim:**
- MVP'de spam/abuse threats minimal
- Basit authentication yeterli
- Production güvenliği secondary

**Proje Devamında Eklicem:**
- Public API açıldığında
- DDoS protection gerekliğinde
- API abuse patterns gözlemlendiğinde

**Kurulum:**
```bash
pip install djangorestframework-throttling
```

---

### 4. Logging & Monitoring

**Neden Eklemedim:**
- Development aşaması, console logs yeterli
- File logging setup karmaşık
- Observability MVP'de secondary

**Proje Devamında Eklicem:**
- Production deployment
- Error tracking (Sentry)
- Performance monitoring

**Kurulum:**
```bash
pip install sentry-sdk
```

---

### 5. Unit/Integration Tests

**Neden Eklemedim:**
- MVP validation aşaması
- Manual testing hızlı
- Test setup zamanı > benefit

**Proje Devamında Eklicem:**
- Critical path coverage (%80+)
- CI/CD pipeline kurulduktan sonra
- Component sayısı 20+ olduğunda

**Kurulum:**
```bash
pip install pytest pytest-django
```

---

### 6. API Documentation (Swagger/OpenAPI)

**Neden Eklemedim:**
- Frontend developer API'yi biliyor
- Self-documenting code yeterli
- DRF default schema basit

**Proje Devamında Eklicem:**
- Third-party developers API kullanacaksa
- API versioning başladığında
- Public API olduğunda

**Kurulum:**
```bash
pip install drf-spectacular
```

---

### 7. Database Backup & Recovery

**Neden Eklemedim:**
- Development SQLite kullanıyor
- Backup infrastructure MVP'de gereksiz
- Data loss risk minimal MVP'de

**Proje Devamında Eklicem:**
- Production PostgreSQL deployment
- Automated backup scripts
- Disaster recovery plan

---

### 8. Multi-tenancy

**Neden Eklemedim:**
- Single instance application
- User isolation role-based
- SaaS model MVP'de değil

**Proje Devamında Eklicem:**
- Multiple organizations/spaces
- Data isolation requirements
- Custom per-tenant logic

---

### 9. GraphQL

**Neden Eklemedim:**
- REST API MVP'de yeterli
- GraphQL setup + learning curve
- Over-engineering MVP

**Proje Devamında Eklicem:**
- Complex nested queries
- Frontend data fetching optimize
- Mobile clients bandwidth concern

---

### 10. Message Queue (RabbitMQ)

**Neden Eklemedim:**
- WebSocket real-time yeterli
- Message persistence gerekli değil
- Infrastructure complexity

**Proje Devamında Eklicem:**
- Distributed system kurgusu
- Game event federation
- Notification queue

---

## 📁 Proje Dosya Yapısı

```
CHANCE_GAME_BACKEND/
├── chance_game/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── core/
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   ├── consumers.py
│   ├── urls.py
│   ├── admin.py
│   └── migrations/
│
├── manage.py
├── requirements.txt
└── db.sqlite3
```

---

## ⚡ Hızlı Başlangıç

```bash
# Terminal
python manage.py runserver

# Test API
curl -X POST http://127.0.0.1:8000/api/users/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"password"}'

# WebSocket test
wscat -c "ws://127.0.0.1:8000/ws/game/1/?token=YOUR_TOKEN"
```

---

**Son Güncelleme:** Aralık 2024  
**Durum:** 🚧 Development  
**License:** MIT
