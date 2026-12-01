# FemAgro – Agricultural Information and Marketplace Platform

FemAgro is a Django-based agricultural information and marketplace platform designed to support farmers, agricultural enthusiasts, buyers and other agricultural stakeholders.

The platform provides structured agricultural information, crop and livestock management resources, farming guides, agricultural technology articles and an agricultural marketplace where approved sellers can publish listings and connect with potential buyers.

FemAgro also includes user authentication, content management, contact messaging and a Paystack-powered donation workflow.

**Live website:** https://femagro-project.onrender.com

**GitHub repository:** https://github.com/walepython/FemAgro_project

---

## Features

### Agricultural information
- Agricultural categories and crop information.
- Crop cultivation details, including botanical names, planting methods, soil requirements, seasons and harvesting information.
- Livestock information covering breeds, feeding, housing, breeding and health management.
- Additional product and livestock image galleries.
- Agricultural guides and educational resources.
- Agricultural technology information.
- Practical farming tips.
- Agricultural blog articles.

### Agricultural marketplace
- Seller registration.
- Seller profiles and business information.
- Seller verification and approval workflow.
- Seller dashboard.
- Marketplace listing creation and management.
- Product enquiries from potential buyers.
- Enquiry status tracking.
- Public marketplace listings.
- Direct buyer-to-seller contact rather than integrated online marketplace checkout.

### Content management
- Django administration dashboard.
- Manage agricultural categories, products and livestock.
- Manage farming guides and technology articles.
- Manage blog posts and testimonials.
- CKEditor 5 rich-text editing.
- Manage marketplace sellers and listing approvals.
- Manage contact messages and donation records.

### User functionality
- User registration.
- User login and logout.
- Agricultural content search.
- Category filtering.
- Crop filtering by season and soil type.
- Paginated category listings.
- Contact form and message management.
- Seller registration and dashboard access.

### Donation system
- Paystack transaction initialization.
- Donation records and transaction references.
- Payment callback and webhook endpoints.
- Transaction verification.
- Donation status tracking.
- Donor confirmation and administrator notification emails.

**Payment note:** Paystack is configured for test-mode development and testing. Live payment processing is not enabled as part of this deployment documentation. The monthly donation selection field does not establish recurring subscription billing.

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Django 6.0.3 | Backend web framework |
| PostgreSQL | Production database |
| SQLite | Local development database |
| HTML | Page structure |
| CSS | Styling |
| JavaScript | Frontend interactions |
| CKEditor 5 | Rich-text editing |
| Pillow | Image processing |
| Paystack | Donation payment integration (test mode) |
| Gmail SMTP | Email delivery |
| python-decouple | Environment variable configuration |
| Requests | HTTP communication |
| Gunicorn | Production application server |
| WhiteNoise | Static file serving |
| dj-database-url | Database URL configuration |
| Cloudinary | Production image and media storage |
| Render | Web application hosting |
| Neon | Managed PostgreSQL hosting |

---

## Project Architecture

FemAgro follows Django's Model-View-Template (MVT) architecture.

- **Models:** Define application data and database relationships.
- **Views:** Handle requests, application logic and responses.
- **Templates:** Provide the HTML presentation layer.
- **URLs:** Connect incoming requests to the appropriate views.

Important project locations:

```text
Agric_Farm/
│
├── Agric_Farm/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── AgricApp/
│   ├── migrations/
│   ├── templates/
│   ├── models.py
│   ├── views.py
│   ├── forms.py
│   ├── admin.py
│   └── urls.py
│
├── template/
├── static/
├── media/
├── requirements.txt
├── manage.py
├── .env.example
├── .gitignore
├── README.md
└── DOCUMENTATION.md
```

This is a simplified overview; additional application directories and files may exist.

---

## Installation and Local Development

### 1. Clone the repository

```bash
git clone https://github.com/walepython/FemAgro_project.git
```

### 2. Enter the project directory

```bash
cd FemAgro_project
```

### 3. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root, alongside `manage.py`.

Use `.env.example` as a reference. A typical local development configuration includes:

```env
SECRET_KEY=your_local_django_secret_key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DATABASE_URL=

PAYSTACK_PUBLIC_KEY=your_paystack_test_public_key
PAYSTACK_SECRET_KEY=your_paystack_test_secret_key

EMAIL_HOST_USER=your_email_address
EMAIL_HOST_PASSWORD=your_gmail_app_password

CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret
```

Use your own credentials privately. Never commit `.env` to GitHub.

For local development, an empty `DATABASE_URL` allows the application to use SQLite.

Cloudinary credentials are used when configuring Cloudinary storage. The local development storage backend uses the local filesystem when `DEBUG=True`.

### 6. Apply database migrations

```bash
python manage.py migrate
```

### 7. Create an administrator account

```bash
python manage.py createsuperuser
```

### 8. Start the development server

```bash
python manage.py runserver
```

Open:

```text
http://127.0.0.1:8000/
```

The root URL redirects to `/farm/`.

---

## Application URLs

| URL | Purpose |
|---|---|
| `/` | Redirects to the agricultural homepage |
| `/farm/` | Homepage |
| `/farm/about/` | About page |
| `/farm/services/` | Services |
| `/farm/category/<slug>/` | Agricultural category |
| `/farm/crop/<id>/` | Crop details |
| `/farm/livestock/` | Livestock listings |
| `/farm/livestock/<id>/` | Livestock details |
| `/farm/blog/` | Blog |
| `/farm/guides/` | Farming guides |
| `/farm/farm-technology/` | Agricultural technology |
| `/farm/search/` | Search |
| `/farm/contact/` | Contact page |
| `/farm/signup/` | User registration |
| `/farm/login/` | User login |
| `/farm/logout/` | User logout |
| `/farm/donate/` | Donation page |
| `/farm/marketplace/` | Public marketplace |
| `/marketplace/seller/register/` | Seller registration |
| `/marketplace/seller/dashboard/` | Seller dashboard |
| `/marketplace/admin-dashboard/` | Marketplace administration |
| `/admin/` | Django administration |
| `/ckeditor5/` | CKEditor 5 integration |

Additional marketplace routes may be defined in the application URL configuration.

---

## Marketplace Workflow

FemAgro's marketplace uses a seller approval and direct-contact model.

The general workflow is:

1. A user creates an account or logs in.
2. The user registers as a seller.
3. A seller profile is created with a pending verification status.
4. An administrator reviews the seller registration.
5. An approved seller can manage marketplace listings.
6. Potential buyers can view public listings and send product enquiries.
7. Sellers can manage and respond to enquiries through their dashboard.

The marketplace facilitates buyer-seller contact. It does not currently provide an integrated online checkout or marketplace payment settlement system.

---

## Database Configuration

FemAgro supports two database configurations:

| Environment | Database |
|---|---|
| Local development | SQLite |
| Production | Neon PostgreSQL |

The database connection is configured through `DATABASE_URL`.

Production configuration requires a database URL and enables SSL for PostgreSQL connections.

The application also disables PostgreSQL server-side cursors for compatibility with the production connection configuration.

Database credentials must be stored in private environment variables, never in source code.

### Production database content

The initial production content import transferred 557 public records:

| Content type | Records |
|---|---:|
| Categories | 11 |
| Guides | 11 |
| Technologies | 10 |
| Products | 74 |
| Livestock | 37 |
| Product images | 404 |
| Blog posts | 7 |
| Testimonials | 3 |
| **Total** | **557** |

User accounts, donations, contact messages and marketplace account-related records were intentionally excluded from this initial public-content import.

---

## Static Files and Media Storage

### Static files

FemAgro uses Django static files and WhiteNoise for production static file handling.

The production static storage backend is:

```python
whitenoise.storage.CompressedManifestStaticFilesStorage
```

Build and collect static files using:

```bash
python manage.py collectstatic --noinput
```

### Media files

Local development uses Django filesystem storage.

Production uses Cloudinary through:

```python
cloudinary_storage.storage.MediaCloudinaryStorage
```

Cloudinary stores and serves uploaded images, including agricultural products, livestock, guides, technology articles and gallery images.

Production Cloudinary credentials must be configured privately through the hosting provider's environment settings.

Do not commit Cloudinary API credentials or expose them in public documentation.

---

## Donation Payment Integration

FemAgro integrates Paystack for donation transaction initialization and verification.

The integration includes:

- Transaction initialization.
- Payment redirection.
- Transaction verification.
- Callback handling.
- Webhook processing.
- Donation status updates.
- Donor confirmation emails.
- Administrator notification emails.

Before a donation is marked as paid, the application verifies the transaction with Paystack.

The verification process checks:
- Transaction status.
- Exact transaction reference.
- Expected donation amount in kobo.
- NGN currency.

The webhook validates the `X-Paystack-Signature` using HMAC SHA512 before processing an event.

Donation updates use database transaction handling and row locking to help prevent duplicate processing.

### Payment configuration

Paystack test credentials are used for development and testing.

Live payment processing is not enabled by this deployment setup. Any future production payment activation requires an authorized account holder to review and configure the payment provider's production account and credentials.

The monthly donation selection does not currently establish recurring billing.

---

## Email Configuration

FemAgro uses Gmail SMTP for application email delivery.

Required variables:

```env
EMAIL_HOST_USER=your_email_address
EMAIL_HOST_PASSWORD=your_gmail_app_password
```

Email is used for donation notifications and other configured application messages.

Use a Gmail App Password where required. Keep the password private.

---

## Production Deployment

FemAgro is deployed using the following architecture:

| Component | Service |
|---|---|
| Application hosting | Render |
| Production database | Neon PostgreSQL |
| Media storage | Cloudinary |
| Source control | GitHub |
| Application server | Gunicorn |
| Static file serving | WhiteNoise |

### Live deployment

```text
https://femagro-project.onrender.com
```

### Render build command

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput
```

### Render start command

The current deployment start command runs database migrations before starting Gunicorn:

```bash
python manage.py migrate --noinput && gunicorn Agric_Farm.wsgi:application
```

### Production environment variables

Configure these privately in the Render service environment settings:

| Variable | Purpose |
|---|---|
| `DEBUG` | Production debug setting; `False` |
| `SECRET_KEY` | Production Django secret |
| `ALLOWED_HOSTS` | Allowed production hostname |
| `CSRF_TRUSTED_ORIGINS` | Trusted HTTPS origin |
| `DATABASE_URL` | Neon PostgreSQL connection URL |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret |
| `EMAIL_HOST_USER` | Email account |
| `EMAIL_HOST_PASSWORD` | Email app password |
| `PAYSTACK_PUBLIC_KEY` | Paystack test public key |
| `PAYSTACK_SECRET_KEY` | Paystack test secret key |

Never put actual secret values in README files, source code or GitHub.

### Deployment notes

- Production uses PostgreSQL, not the local SQLite database.
- Production media files use Cloudinary.
- Static files are collected during the Render build.
- Database migrations are applied during service startup using the configured start command.
- Render Free services may sleep after inactivity and may have resource limitations.
- Neon and Cloudinary usage is subject to their respective plans and quotas.

---

## Development Checks

Run Django system checks:

```bash
python manage.py check
```

Check for missing migrations:

```bash
python manage.py makemigrations --check
```

Apply migrations:

```bash
python manage.py migrate
```

Run tests:

```bash
python manage.py test
```

Check migration status:

```bash
python manage.py showmigrations
```

Run deployment checks:

```bash
python manage.py check --deploy
```

---

## Security Considerations

- Keep `DEBUG=False` in production.
- Use a strong production `SECRET_KEY`.
- Restrict `ALLOWED_HOSTS` to trusted hostnames.
- Configure HTTPS and trusted CSRF origins.
- Keep database, email, Paystack and Cloudinary credentials private.
- Use secure cookie settings in production.
- Maintain database backups.
- Review administrator accounts and access permissions.
- Keep payment processing in test mode until appropriately authorized and reviewed.
- Never commit `.env` files or database connection strings.

---

## Future Development Opportunities

Potential improvements include:

- Agricultural weather information.
- Crop recommendation features.
- Advanced agricultural search.
- User profiles and saved farming resources.
- Marketplace enhancements and seller analytics.
- Improved buyer-seller communication.
- Agricultural APIs for mobile applications.
- More comprehensive database backup automation.
- Additional payment reconciliation features.

---

## Repository

GitHub:

https://github.com/walepython/FemAgro_project

## License

Add a chosen open-source or proprietary license before distributing the project.