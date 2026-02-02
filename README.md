# SocialNepal 🇳🇵

AI-powered social media content generation and scheduling platform for Nepali businesses.

## Features

- 🤖 **AI Content Generation** - Generate captions in English, Nepali, or Romanized Nepali using Ollama (gemma3:4b)
- 🎨 **AI Image Generation** - Create visuals using ImageRouter API
- 📅 **Content Calendar** - Schedule posts with monthly/weekly views
- 📱 **Social Publishing** - Connect and publish to Facebook & Instagram
- 📊 **Analytics Dashboard** - Track post performance and engagement
- 🏢 **Brand Profile** - Train AI with your brand voice and target audience

## Tech Stack

| Layer       | Technology                           |
| ----------- | ------------------------------------ |
| Frontend    | Next.js 14, TypeScript, Tailwind CSS |
| Backend     | Python FastAPI                       |
| Database    | PostgreSQL                           |
| Text AI     | Ollama (gemma3:4b)                   |
| Image AI    | ImageRouter API                      |
| Social APIs | Meta Graph API                       |

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.10+
- PostgreSQL
- Docker (optional)
- Ollama with gemma3:4b model

### 1. Clone and Setup

```bash
cd "BIT310 Business Development Project"
```

### 2. Start PostgreSQL

```bash
docker-compose up -d
```

### 3. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env with your API keys

# Start backend
uvicorn app.main:app --reload
```

### 4. Frontend Setup

```bash
cd frontend
npm install

# Copy environment file
cp .env.example .env.local
# Edit .env.local with your settings

# Start frontend
npm run dev
```

### 5. Access Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Environment Variables

### Backend (.env)

```env
DATABASE_URL=postgresql://socialnepal:socialnepal123@localhost:5432/socialnepal
SECRET_KEY=your-secret-key
OLLAMA_HOST=http://localhost:11434
IMAGEROUTER_API_KEY=your-imagerouter-key
META_APP_ID=your-meta-app-id
META_APP_SECRET=your-meta-app-secret
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXTAUTH_SECRET=your-secret
```

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/           # Route handlers
│   │   ├── core/          # Config, DB, security
│   │   ├── models/        # SQLAlchemy models
│   │   ├── schemas/       # Pydantic schemas
│   │   ├── services/      # AI, Image, Meta services
│   │   └── tasks/         # Background scheduler
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/           # Next.js pages
│   │   └── lib/           # API client, auth context
│   └── package.json
└── docker-compose.yml
```

## API Endpoints

| Endpoint                     | Description            |
| ---------------------------- | ---------------------- |
| `POST /api/auth/register`    | User registration      |
| `POST /api/auth/login`       | User login             |
| `POST /api/brand/setup`      | Create brand profile   |
| `POST /api/content/ideas`    | Generate content ideas |
| `POST /api/content/caption`  | Generate captions      |
| `POST /api/content/image`    | Generate images        |
| `POST /api/posts`            | Create/schedule posts  |
| `GET /api/analytics/summary` | Get analytics          |

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is part of BIT310 Business Development Project.

---

Made with ❤️ in Nepal 🇳🇵
