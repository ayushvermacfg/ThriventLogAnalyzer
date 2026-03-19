# Log Analyzer Frontend

Vite + React + JavaScript frontend for the Log Analyzer application.

## Features

- **Database Explorer**: Browse schemas and tables
- **Analytics Dashboard**: View top tables, unused tables, usage trends
- **User Analysis**: Track user access patterns
- **Log Viewer**: Browse and filter query logs with pagination
- **Settings**: Manage database connections and upload log files
- **Theme Support**: Light/dark mode toggle
- **Responsive Design**: Works on desktop and tablet

## Requirements

- Node.js 16+
- npm or yarn

## Installation

1. Install dependencies:
```bash
npm install
```

2. Ensure backend is running on `http://localhost:8000`

## Development

Run the development server:
```bash
npm run dev
```

The app will open at `http://localhost:5173`.

## Building

Build for production:
```bash
npm run build
```

Preview production build:
```bash
npm run preview
```

## Project Structure

```
src/
├── main.jsx             # Entry point
├── App.jsx              # Main app with routing
├── api/
│   └── client.js        # Axios API client
├── store/
│   └── appStore.js      # Zustand global state
├── components/
│   ├── Layout/          # Navbar, theme toggle
│   ├── Forms/           # Connection and log upload forms
│   ├── Catalog/         # Schema tree, table list
│   ├── Analytics/       # Metrics cards, charts
│   └── Logs/            # Log table
├── pages/
│   ├── Dashboard.jsx    # Main dashboard
│   ├── Explorer.jsx     # Database explorer
│   └── Settings.jsx     # Settings and connections
└── styles/
    └── globals.css      # Global styles
```

## Pages

### Dashboard
- Summary metrics (total events, unique users, top table, p95 duration)
- Top tables chart and table
- Unused tables list

### Explorer
- Schema tree browser (expandable)
- Selected table details
- Table usage time series chart
- Log entries for selected table

### Settings
- Add/manage database connections
- Test connections
- Upload CSV log files
- Generate simulated data

## State Management

Uses Zustand for global state:
- Selected connection
- Time range filters
- Theme preference
- Saved views

## API Integration

All API calls through `src/api/client.js`:
- Base URL: `http://localhost:8000/api`
-  Timeout: 30s
- Error handling with user feedback

## Styling

- CSS variables for theming (light/dark)
- Responsive grid layouts
- Mobile-friendly design
- Charts via Recharts
- Table utilities via TanStack Table (configured but simplified in initial components)

## Environment

Backend must be available at `http://localhost:8000` (configured in `vite.config.js` proxy).

## Notes

- Uses React 18 with hooks
- React Router for client-side routing
- Dayjs for date handling
- Recharts for data visualization
- No authentication required (local dev only)
- LocalStorage for theme and saved views
- Debouncing on filters via simple onChange handlers
