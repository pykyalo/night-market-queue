# Night Market Queue System

A lightweight web application for managing queues at a busy night market. Built with Django and containerized with Docker.

## Features

- **Vendor Management**: Multiple food vendors can operate independently
- **Queue System**: Visitors can join vendor queues and receive ticket confirmations
- **Status Tracking**: Real-time queue position and wait time estimates
- **Modern UI**: Clean, mobile-friendly interface with loading states
- **API Endpoints**: RESTful API for queue operations

## Tech Stack

- **Backend**: Django 5.1 with Django REST Framework
- **Database**: PostgreSQL
- **Frontend**: HTML/CSS with TailwindCSS and Lucide icons
- **Dependency Management**: Poetry
- **Containerization**: Docker & Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Poetry (for local development)

### Running with Docker

#### Quick Start with Makefile

1. Clone the repository and navigate to the project directory:

```bash
cd night-market-queue
```

2. Complete setup with one command:

```bash
make setup
```

This will build images, start services, run migrations, and create sample data.

3. Visit the application:
   - Main app: http://localhost:8000
   - Admin panel: http://localhost:8000/admin

#### Available Make Commands

```bash
make help          # Show all available commands
make up            # Start services
make down          # Stop services
make logs          # View logs
make shell         # Open shell in web container
make migrate       # Run database migrations
make sample-data   # Create sample data
make superuser     # Create Django superuser
make test          # Run tests
make clean         # Remove containers and volumes
```

#### Manual Docker Commands

Alternatively, you can use Docker Compose directly:

```bash
# Prerequisites: Python 3.10+, PostgreSQL, Poetry

# Install dependencies
poetry install

# Setup database
createdb night_market
cp .env.example .env
# Edit .env with your PostgreSQL credentials

# Initialize application
poetry run python manage.py migrate
poetry run python manage.py createsuperuser
poetry run python manage.py create_sample_data

# Start development server
poetry run python manage.py runserver
```

## Architecture

### Backend Stack

- **Django 5.1**: Web framework with ORM and admin interface
- **PostgreSQL**: Primary database with UUID support
- **Django REST Framework**: API layer for frontend interactions
- **Docker**: Containerized development and deployment

### Frontend Stack

- **Server-rendered HTML**: Django templates for SEO and accessibility
- **TailwindCSS**: Utility-first styling with responsive design
- **Vanilla JavaScript**: Progressive enhancement without framework overhead
- **Lucide Icons**: Professional iconography

### Key Design Decisions

- **Static Ticket Numbers**: Like physical systems, ticket numbers never change
- **Dynamic Position Calculation**: "People ahead" updates in real-time
- **Single Page Management**: All operations in one interface to avoid context switching
- **Mobile-first Design**: Responsive across all device sizes

## Usage Guide

### For Customers

1. **Browse Vendors**: View available vendors and current queue lengths
2. **Join Queue**: Enter your name (optional) and click "Join Queue"
3. **Get Ticket**: Receive ticket number and estimated wait time
4. **Check Status**: Use ticket ID to check current position anytime

### For Vendors/Staff

1. **Access Live Board**: Right panel shows all active tickets
2. **Call Customers**: Click green phone icon to call next person
3. **Update Status**: Use quick action buttons (serve, no-show, cancel)
4. **View Details**: Click info icon for complete ticket information
5. **Navigate**: Click vendor names to scroll to their section

## Available Commands

```bash
# Docker Operations
make up            # Start all services
make down          # Stop all services
make build         # Rebuild containers
make logs          # View application logs
make shell         # Access Django shell
make psql          # Access PostgreSQL shell

# Django Operations
make migrate       # Run database migrations
make sample-data   # Create sample vendors and tickets
make superuser     # Create admin user
make test          # Run test suite
make collectstatic # Collect static files for production
```

## API Reference

### Core Endpoints

- `POST /api/join/` - Join a vendor's queue
- `GET /api/ticket/{uuid}/` - Retrieve ticket details and status
- `POST /api/ticket/{uuid}/update-status/` - Update ticket status (admin)
- `GET /api/vendor/{id}/queue/` - View specific vendor's queue
- `GET /api/live-board/` - Real-time dashboard data

### Example Requests

```bash
# Join a queue
curl -X POST http://localhost:8000/api/join/ \
  -H "Content-Type: application/json" \
  -d '{"vendor_id": 1, "customer_name": "Alice"}'
  -d '{"vendor_id": 1, "customer_name": "John Doe"}'
```

Check ticket status:

```bash
curl http://localhost:8000/api/ticket/<ticket-uuid>/
```

## Project Structure

```
night-market-queue/
├── config/                 # Django settings
├── queue_system/          # Main application
│   ├── models.py          # Data models
│   ├── views.py           # API views
│   ├── serializers.py     # DRF serializers
│   ├── urls.py           # URL routing
│   └── management/       # Custom commands
├── templates/            # HTML templates
├── docker-compose.yml   # Docker services
├── Dockerfile           # Container definition
└── pyproject.toml      # Poetry dependencies
```

## Key Design Assumptions

1. **Simple Queue Model**: FIFO (First In, First Out) queue system
2. **Vendor Independence**: Each vendor manages their own queue
3. **Position-Based System**: Queue positions are sequential integers
4. **Minimal Authentication**: No user accounts required (anonymous queuing)
5. **UUID Tickets**: Secure, unique identifiers for queue tickets
6. **Estimated Wait Times**: Simple 2-minute-per-person calculation

## Major Tradeoffs

1. **Client-side Polling**: Used 3-second polling instead of WebSockets for infrastructure simplicity
2. **Database-based Queues**: PostgreSQL rather than Redis for easier deployment
3. **Manual Status Checking**: No push notifications to reduce complexity
4. **Rich Interface**: Live board and modals instead of simple page redirects for better UX
5. **Static Ticket Numbers**: Ticket numbers don't change (like physical systems) vs dynamic positioning

## Next Steps (Additional 2 Hours)

### High Priority

1. **WebSocket Integration**: Replace polling with real-time updates using Django Channels
2. **Advanced Queue Analytics**: Average wait times, peak hours, abandonment rates
3. **Enhanced Mobile Experience**: PWA capabilities, push notifications, QR codes
4. **Vendor Management Features**: Service time estimates, capacity limits, business hours

### Medium Priority

5. **Notification System**: SMS/email alerts when customers are called
6. **Advanced Queue Features**: Priority queuing, group reservations
7. **Testing**: Comprehensive test suite for models, views, and API
8. **Multi-Language Support**: Internationalization for diverse markets

### Low Priority

9. **Payment Integration**: Pre-ordering and payment capabilities
10. **Advanced Authentication**: User accounts and vendor dashboards

## Environment Variables

Create a `.env` file with:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
DATABASE_URL=postgres://postgres:postgres@localhost:5432/night_market
```

## Testing

Run tests locally:

```bash
poetry run python manage.py test
```

## Production Considerations

1. **Security**: Change SECRET_KEY, disable DEBUG, configure ALLOWED_HOSTS
2. **Database**: Use managed PostgreSQL service
3. **Static Files**: Configure CDN for static assets
4. **Monitoring**: Add logging and error tracking
5. **Scaling**: Consider Redis for session management and caching

## License

This project is built as a technical demonstration for the Night Market Queue take-home assignment.
