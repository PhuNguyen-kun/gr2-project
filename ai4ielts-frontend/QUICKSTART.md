# Quick Start - AI4IELTS Frontend

Get the frontend running in 5 minutes.

## Prerequisites

- Node.js 18+ installed
- Backend API running (or update `VITE_BACKEND_BASE_URL`)

## Steps

1. **Install dependencies**

   ```bash
   npm install
   ```

2. **Configure environment**

   ```bash
   cp .env.example .env
   # Edit .env and set VITE_BACKEND_BASE_URL=http://localhost:8000
   ```

3. **Start dev server**

   ```bash
   npm run dev
   ```

4. **Open browser**
   Navigate to `http://localhost:3000`

## What's Included

✅ Vue 3 with Composition API  
✅ TypeScript for type safety  
✅ Element Plus UI components  
✅ Axios for API calls  
✅ SCSS for styling  
✅ Vue Router for navigation  
✅ ESLint + Prettier for code quality

## Project Structure

```
src/
├── api/              # API clients (scoreApi.ts)
├── components/       # Reusable components
│   └── scoring/      # Scoring-specific components
├── constants/        # Constants (API, messages, labels)
├── composables/      # Vue composables (useScore)
├── router/          # Vue Router config
├── styles/          # Global SCSS
├── types/           # TypeScript types
├── utils/           # Utility functions
└── views/           # Page components
```

## Next Steps

- See `SETUP.md` for detailed setup instructions
- See `README.md` for full documentation
- See `IMPLEMENT_PROGRESS.md` for implementation status
