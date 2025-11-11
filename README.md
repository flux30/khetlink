#  KhetLink - Agricultural Equipment Rental Platform

A full-stack web application facilitating peer-to-peer rental of agricultural machinery through a secure, role-based marketplace built on Flask and SQLAlchemy ORM.

## Overview

KhetLink implements a two-sided marketplace architecture enabling equipment owners to list agricultural machinery and renters to discover, evaluate, and initiate rental negotiations through an integrated real-time messaging system. The platform enforces granular role-based access control (RBAC) with three distinct user roles: Buyer, Owner, and Both.

## Core Features

### Authentication & Authorization
- **Email OTP Verification**: Time-bound six-digit OTP with 10-minute expiration window, leveraging Flask-Mail for SMTP-based delivery
- **Password Security**: PBKDF2 hashing via Werkzeug for credential storage
- **Session Management**: Server-side session handling with Flask's secure cookie implementation
- **Role-Based Access Control**: Enforced at route and UI layers to restrict listing creation to Owner/Both roles

### Equipment Discovery
- **Multi-Criteria Search**: Full-text search across product title, description, and location fields using SQLAlchemy ORM filters
- **Category Filtering**: Distinct category-based filtering with dropdown UI for equipment classification
- **Pagination**: Server-side paginated results (12 per page) to optimize query performance and reduce payload size
- **Empty State Handling**: User-guided prompts for zero-result scenarios

### Real-Time Communication
- **Product-Scoped Messaging**: Contextual chat threads linked to specific equipment listings
- **Smart Auto-Refresh**: Asynchronous polling mechanism that updates message container without disrupting in-progress user input or cursor position
- **Timezone Conversion**: UTC storage with IST (Asia/Kolkata) display using pytz for accurate temporal representation

### Media Management
- **Multi-Image Upload**: Support for up to 3 images per listing with client-side preview
- **Image Optimization**: Pillow-based thumbnail generation and compression (1200×1200 max dimensions)
- **Graceful Fallback**: SVG placeholder rendering for listings without associated media

### Social Integration
- **WhatsApp Sharing**: Pre-formatted message generation with product metadata and deep links
- **Clipboard API**: Copy-to-clipboard functionality with execCommand fallback for legacy browser support
- **In-Demand Badges**: Inquiry count aggregation to surface high-engagement listings

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| Runtime | Python | 3.x |
| Web Framework | Flask | 3.0.0 |
| ORM | SQLAlchemy | 3.1.1 |
| Database | SQLite3 | - |
| Templating | Jinja2 | (bundled) |
| Form Handling | Flask-WTF | 1.2.1 |
| Email Service | Flask-Mail | 0.9.1 |
| Password Hashing | Werkzeug | 3.0.1 |
| Image Processing | Pillow | 10.1.0 |
| Timezone Management | pytz | 2024.1 |
| Environment Config | python-dotenv | 1.0.0 |

## Installation

1. **Clone Repository**
   
`git clone https://github.com/flfux30/khetlink.git`

`cd khetlink`

2. **Create Virtual Environment**
   
`python -m venv venv`

`source venv/bin/activate` # macOS/Linux

`venv\Scripts\activate` # Windows

3. **Install Dependencies**
   
`pip install -r requirements.txt`

4. **Configure Environment**
   
Update `config.py` with SMTP credentials:

MAIL_USERNAME = 'your-email@gmail.com'

MAIL_PASSWORD = 'your-app-specific-password'

5. **Initialize Database**
   
`python app.py`

Database schema and demo data seed automatically on first run.

6. **Access Application**
   
Navigate to `http://127.0.0.1:5000`

## Architecture Highlights

### Data Model
- **User**: Polymorphic role field (Buyer/Owner/Both) with profile metadata
- **Product**: JSON-serialized image arrays, availability date ranges, owner foreign key
- **Message**: Product-scoped chat with sender relationship and UTC timestamps
- **OTPVerification**: Time-boxed verification records with expiration logic

### Security Implementation
- Route-level authentication decorators using `functools.wraps`
- Session-based user identification with server-side state
- Secure filename generation via `werkzeug.utils.secure_filename`
- Input validation through WTForms integration

### Frontend Architecture
- Server-side rendering with Jinja2 template inheritance
- Lexend font family for typography consistency
- Dark theme with CSS custom properties for theming
- Vanilla JavaScript for minimal dependency footprint

## Demo Credentials

Email: owner@demo.com

Password: password123

Role: Both (Owner + Buyer)


## API Surface

### Authentication Endpoints
- `POST /signup` - User registration with OTP trigger
- `POST /verify-otp` - OTP validation and account activation
- `POST /login` - Credential-based authentication

### Core Application Routes
- `GET /dashboard` - Paginated product catalog with search/filter
- `GET /product/<id>` - Product detail view with owner metadata
- `POST /create-ad` - Equipment listing creation (Owner/Both only)
- `GET /chat/<product_id>` - Product-scoped messaging interface
- `GET /my-ads` - Listing management dashboard (Owner/Both only)

## Future Enhancements

- **Booking Engine**: Availability calendar with conflict resolution and payment gateway integration
- **Trust Layer**: Rating system with review moderation and verified badge logic
- **Geospatial Search**: PostGIS integration for proximity-based discovery
- **Notification System**: WebSocket-based real-time alerts with email fallback
- **Admin Console**: Moderation dashboard with analytics and audit trails
- **Scalability**: PostgreSQL migration, Redis caching, S3-compatible object storage
