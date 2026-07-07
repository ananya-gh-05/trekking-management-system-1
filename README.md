# Trekking Management System

A web-based platform for browsing, booking, and managing trekking expeditions. Built with Flask, SQLite, and Bootstrap, following a backend-first development approach.

## Project Status: V1 In Progress 🚧

**Current focus:** User authentication (registration, login, session handling)

## Tech Stack
- **Backend:** Flask
- **Database:** SQLite
- **Frontend:** Bootstrap
- **ORM:** SQLAlchemy (assumed — update if using raw SQL)

## Progress Checklist

### ✅ Completed
- [x] Project scaffolding (folder structure: templates, static, models, routes)
- [x] Database schema design
- [x] SQLAlchemy models (User, Trek/Package, etc.)
- [x] Basic Flask app setup (config, `.env` handling)
- [x] Route skeleton (placeholder views for core pages)

### 🚧 In Progress
- [ ] User registration (password hashing via Werkzeug)
- [ ] Login / logout (session-based or Flask-Login)
- [ ] Role-based access (Admin vs Trekker)

### ⏳ Up Next
- [ ] Protected routes (`@login_required` decorators)
- [ ] Trek CRUD (create, read, update, delete trek listings)
- [ ] Booking logic (User ↔ Trek relationship/join table)
- [ ] Admin views (manage treks & bookings)
- [ ] Frontend styling pass with Bootstrap
- [ ] End-to-end V1 testing (register → login → browse → book → view bookings)

### 🔭 V2 (Future)
- [ ] *(To be scoped once V1 is stable)*
