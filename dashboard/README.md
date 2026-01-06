# AuthentityCore Admin Dashboard

Vue.js admin dashboard for AuthentityCore.

## Features

- **Authentication**: Login with project secret
- **Project Management**: Create, view, and manage projects
- **User Management**: Manage users across projects
- **Permission System**: Handle permissions and access control
- **Responsive Design**: Built with Tailwind CSS
- **TypeScript**: Full TypeScript support

## Tech Stack

- **Vue 3**: Progressive JavaScript framework
- **TypeScript**: Type-safe JavaScript
- **Pinia**: State management
- **Vue Router**: Client-side routing
- **Tailwind CSS**: Utility-first CSS framework
- **Vite**: Fast build tool

## Getting Started

### Prerequisites

- Node.js 16+
- Running AuthentityCore backend server

### Installation

1. Install dependencies:
```bash
npm install
```

2. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your API base URL
```

3. Start development server:
```bash
npm run dev
```

The dashboard will be available at `http://localhost:5173`

### Build for Production

```bash
npm run build
```

## Usage

### Environment Configuration

Create a `.env` file in the dashboard directory:

```bash
# For local development (npm run dev)
VITE_API_BASE_URL=http://localhost:8000

# For production (nginx proxy)
# VITE_API_BASE_URL=/api
```

### Login

Use the following credentials for development:
- **Username**: Any existing user
- **Password**: User's password
- **Project Secret**: `master-key-for-development-only` (from docker-compose.yml)

### Navigation

- **Dashboard**: Overview with statistics
- **Projects**: Manage projects and their resources
- **Users**: Manage system users
- **Groups**: Manage user groups
- **Permissions**: Manage permissions
- **External Objects**: Manage external objects

## API Integration

The dashboard communicates with the AuthentityCore backend through:

- **Internal API** (`/api/internal/*`): Admin operations (projects, users, groups)
- **External API** (`/api/v1/*`): Public operations (login, permissions check)

All API calls are handled through isolated model classes in `src/api/models/`.

## Project Structure

```
src/
├── api/                 # API client and models
│   ├── api.ts          # Base API client
│   ├── base.ts         # Base API model class
│   └── models/         # API model classes
├── components/         # Reusable Vue components
├── stores/             # Pinia stores
├── router/             # Vue Router configuration
├── types/              # TypeScript type definitions
├── views/              # Page components
├── App.vue             # Root component
└── main.ts             # Application entry point
```

## Development

### Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run preview` - Preview production build

### Code Style

- Use TypeScript for all new code
- Follow Vue 3 Composition API patterns
- Use Pinia for state management
- Keep components small and focused
- Use Tailwind CSS for styling

## Contributing

1. Follow the existing code structure
2. Add TypeScript types for new features
3. Test API integrations thoroughly
4. Update documentation as needed

## License

This project is part of AuthentityCore.
