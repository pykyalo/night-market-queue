# Night Market Queue - Design Documentation

## Overview

A queue management system for night market vendors, built with Django + PostgreSQL backend and responsive frontend. The system allows customers to join vendor queues and provides management tools for vendors.

## Key Assumptions

### Queue System Design

- **Static Ticket Numbers**: Like physical ticket systems (deli counter), ticket numbers never change. Position is calculated dynamically via "people ahead of you"
- **Multiple Concurrent Calls**: Vendors can call multiple customers simultaneously (multiple staff, batch preparation, different service speeds)
- **Optional Customer Names**: Names are optional to reduce friction - anonymous tickets are perfectly valid
- **Vendor-Specific Queues**: Each vendor maintains independent queues with no cross-vendor dependencies

### Technical Architecture

- **Single-Page Application**: All queue management happens in one interface to avoid context switching
- **RESTful API Design**: Clean separation between frontend and backend for future scalability
- **Real-time Updates**: 3-second auto-refresh for live board to balance responsiveness with server load
- **Responsive Design**: Mobile-first approach with progressive enhancement for larger screens

## Biggest Tradeoffs

### 1. **Scope vs Timeline** (Chose: Rich Feature Set)

**Tradeoff**: Built full queue management system instead of minimal MVP

- **Why**: Provide complete user journey rather than minimal prototype
- **Cost**: Significantly exceeded 1-hour timebox
- **Benefit**: Addresses real-world complexity and UX requirements

### 2. **Real-time vs Simplicity** (Chose: Client-side Polling)

**Tradeoff**: JavaScript polling instead of WebSockets/Server-Sent Events

- **Why**: Simpler infrastructure, works across all browsers/networks
- **Cost**: Slightly higher server load, not truly real-time
- **Benefit**: Deployable without complex infrastructure dependencies

### 3. **UI Complexity vs Usability** (Chose: Rich Interface)

**Tradeoff**: Live board panel + modals instead of simple page redirects

- **Why**: Professional queue management needs contextual workflow
- **Cost**: More complex frontend state management
- **Benefit**: Vendors can manage entire operation from single interface

### 4. **Database Design vs Performance** (Chose: Audit Trail)

**Tradeoff**: Full ticket logging vs minimal status tracking

- **Why**: Production systems need audit trails and analytics capability
- **Cost**: Additional storage and complexity
- **Benefit**: Enables future features like wait time analytics, dispute resolution

## Architecture Decisions

### Backend: Django + PostgreSQL

- **Django**: Rapid development, ORM, built-in admin
- **PostgreSQL**: ACID compliance for queue data, UUID support
- **Docker**: Consistent development/deployment environments

### Frontend: Server-rendered + Progressive Enhancement

- **Django Templates**: SEO-friendly, works without JavaScript
- **TailwindCSS**: Utility-first styling, responsive design
- **Lucide Icons**: Consistent iconography
- **Vanilla JavaScript**: No framework overhead, direct control

### API Design: RESTful with Clear Semantics

- `POST /api/join/` - Join queue
- `GET /api/ticket/{id}/` - Check status
- `POST /api/ticket/{id}/update-status/` - Admin actions
- `GET /api/live-board/` - Real-time dashboard data

## What Would Be Improved Next (+2 Hours)

### 1. **WebSocket Integration** (45 minutes)

Replace polling with real-time updates using Django Channels

- Instant status updates across all clients
- Reduce server load from constant polling
- Better user experience for busy periods

### 2. **Advanced Queue Analytics** (30 minutes)

- Average wait times per vendor
- Peak hours identification
- Queue abandonment rates
- Customer satisfaction metrics

### 3. **Enhanced Mobile Experience** (30 minutes)

- PWA capabilities for offline ticket storage
- Push notifications when called
- QR code ticket generation for easy sharing
- Swipe gestures for quick actions

### 4. **Production Optimizations** (15 minutes)

- CDN integration for static asset delivery
- Static file versioning and cache headers
- Database connection pooling
- Redis caching for session management

## Production Readiness

### Security

- CSRF protection on all forms
- SQL injection prevention via ORM
- Environment-based configuration
- Input validation and sanitization

### Scalability

- Database indexes on frequently queried fields
- Efficient query patterns (select_related, prefetch_related)
- Stateless API design for horizontal scaling
- Standard static file handling with collectstatic

### Monitoring & Operations

- Error handling with user-friendly messages
- Audit logging for all queue operations
- Environment-specific settings
- Docker containerization for consistent deployments

## Conclusion

The implementation focuses on balancing feature richness with maintainability for queue management operations. The system architecture supports deployment at night markets or similar venues requiring queue coordination.
