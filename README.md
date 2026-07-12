# Trekking Management System

A web-based platform for browsing, booking, and managing trekking expeditions. Built with Flask, SQLite, and Bootstrap, following a backend-first development approach.

## Project Status: Final touch ups & corrections remain 🚧


## Tech Stack
- **Backend:** Flask
- **Database:** SQLite
- **Frontend:** Bootstrap
- **ORM:** SQLAlchemy

## Progress Checklist

### ✅ Completed
- [x] Project scaffolding (folder structure: templates, static, models, routes)
- [x] Database schema design
- [x] SQLAlchemy models (User, Trek/Package, etc.)
- [x] Basic Flask app setup (config, `.env` handling)
- [x] Route skeleton (placeholder views for core pages)
- [x] User registration (password hashing via Werkzeug)
- [x] Login / logout (session-based or Flask-Login)
- [x] Role-based access (Admin vs Trekker)
- [x] Protected routes (`@login_required` decorators)
- [x] Trek CRUD (create, read, update, delete trek listings)
- [x] Booking logic (User ↔ Trek relationship/join table)
- [x] Admin views (manage treks & bookings)
- [x] Frontend styling pass with Bootstrap

### Yet to be done
- [x] End-to-end testing (register → login → browse → book → view bookings)

### 🔭 V2 (Future)
- [ ] Asynchronous Task Queuing (Celery & Redis)
- [ ] Production-Grade Database Migration
- [ ] RESTful API Extraction (using Flask-RESTful or FastAP)
