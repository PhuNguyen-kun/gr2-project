# AI4IELTS Frontend (Vue3 + Element Plus)

Vue3 frontend for IELTS Writing Task 2 scoring, consuming Laravel backend API.

## 🎯 Overview

A clean, professional UI inspired by tools like Grammarly/LexiBot that:

- Provides essay input form with live word count
- Displays scoring results (overall band + 4 criteria)
- Shows detailed feedback (paragraphs, suggestions, vocabulary, grammar)
- Lists grammar errors with suggestions
- Handles errors gracefully with Vietnamese messages

## 📁 Project Structure

```
ai4ielts-frontend/
├── src/
│   ├── api/
│   │   └── scoreApi.ts           # API client
│   ├── components/scoring/
│   │   ├── EssayInputPanel.vue
│   │   ├── ScoreSummaryCard.vue
│   │   ├── FeedbackTabs.vue
│   │   └── GrammarErrorList.vue
│   ├── constants/
│   │   ├── api.ts                # API endpoints
│   │   ├── messages.ts           # Vietnamese messages
│   │   └── score.ts              # Criteria labels
│   ├── types/
│   │   └── score.ts              # TypeScript types
│   ├── views/
│   │   └── ScoringView.vue       # Main page
│   └── styles/
│       ├── _variables.scss        # SCSS variables
│       └── scoring.scss           # Global styles
└── .env.example                   # Environment template
```

## 🔧 Configuration

Create `.env` file:

```env
VITE_BACKEND_BASE_URL=http://localhost:8000
```

## 🚀 Development

### Prerequisites

- Node.js 18+
- npm or yarn

### Setup

```bash
# Install dependencies
npm install

# Copy environment file
cp .env.example .env

# Configure .env with backend URL
```

### Running

```bash
# Development server
npm run dev
```

## 📦 Dependencies

- Vue 3 (Composition API)
- Element Plus (UI components)
- Axios (HTTP client)
- TypeScript
- SCSS

## 🎨 Features

- **Modern UI**: Gradient cards, rounded corners, soft shadows
- **Responsive**: Desktop-first, mobile-friendly
- **Live word count**: Real-time counting as user types
- **Color-coded scores**: Visual progress bars with color ranges
- **Error handling**: Vietnamese error messages from backend codes
- **Loading states**: Disabled inputs during API calls
- **Smooth UX**: Auto-scroll to results after scoring

## 📝 Notes

- All user-facing text is in Vietnamese
- Error messages are mapped from backend error codes
- See `IMPLEMENT_PROGRESS.md` for detailed implementation status
