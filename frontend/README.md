# StockScope frontend

React 19 and TypeScript, built with Create React App. Charts use Recharts, and TanStack Query handles requests and caching.

```bash
npm ci
npm start         # http://localhost:3000, expects the API on http://localhost:5000
npm run build     # production build in build/
```

Set `REACT_APP_API_BASE_URL` to use an API at another address.

| Folder | Contents |
|---|---|
| `src/screens/` | Dashboard, charts page and ticker page |
| `src/components/` | Panels and cards |
| `src/api/` | API client, one file per endpoint, and query hooks |
| `src/structures/` | Grid, containers and loading states ([grid guide](docs/GRID_COMPONENT_GUIDE.md)) |
| `src/styles/` | One CSS file per component ([style guide](src/styles/CSS_GUIDE.md)) |
