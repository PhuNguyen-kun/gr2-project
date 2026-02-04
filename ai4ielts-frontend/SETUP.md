# Setup Guide - AI4IELTS Frontend

Quick setup guide for the Vue3 frontend project.

## Prerequisites

- Node.js 18+ and npm/yarn
- Backend Laravel API running (or configure `VITE_BACKEND_BASE_URL` to point to your backend)

## Installation Steps

### 1. Install Dependencies

```bash
cd ai4ielts-frontend
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your backend URL:

```env
VITE_BACKEND_BASE_URL=http://localhost:8000
```

### 3. Run Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Project Structure

```
src/
├── api/              # API clients
├── components/       # Vue components
├── constants/        # Constants (API endpoints, messages, etc.)
├── router/           # Vue Router configuration
├── styles/           # Global SCSS styles
├── types/            # TypeScript type definitions
└── views/            # Page components
```

## Key Files

- `src/main.ts` - App entry point, Element Plus setup
- `src/App.vue` - Root component
- `src/router/index.ts` - Router configuration
- `src/views/ScoringView.vue` - Main scoring page
- `vite.config.ts` - Vite configuration with path aliases

## Development

- **Hot reload**: Changes are automatically reflected
- **TypeScript**: Full type safety enabled
- **Path aliases**: Use `@/` prefix for imports from `src/`
- **SCSS**: Global variables available in all components

## Build for Production

```bash
npm run build
```

Output will be in `dist/` directory.

## Troubleshooting

### Element Plus icons not showing

Make sure `@element-plus/icons-vue` is installed and icons are registered in `main.ts`.

### API calls failing

Check that `VITE_BACKEND_BASE_URL` in `.env` points to your backend API.

### TypeScript errors

Run `npm run lint` to check for type errors and fix them.
