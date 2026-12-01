# FemAgro – Technical Documentation

## 1. Project Overview

FemAgro is an agricultural information and marketplace platform developed using Python and Django.

The platform provides agricultural information, including crop cultivation, livestock management, farming guides, agricultural technology and educational articles.

It also provides a marketplace where approved sellers can publish agricultural product listings and communicate with potential buyers.

Other application features include:

- User registration and authentication.
- Agricultural content management.
- Seller registration and approval.
- Marketplace listings and product enquiries.
- Contact messaging.
- Donation transaction processing through Paystack.
- Email notifications.

### Production website

https://femagro-project.onrender.com

### Source repository

https://github.com/walepython/FemAgro_project

---

## 2. Technology Stack

| Component | Implementation |
|---|---|
| Programming language | Python |
| Backend framework | Django 6.0.3 |
| Local development database | SQLite |
| Production database | Neon PostgreSQL |
| Frontend | HTML, CSS and JavaScript |
| Rich-text editor | django-ckeditor-5 |
| Image processing | Pillow |
| HTTP client | Requests |
| Payment provider | Paystack (test mode) |
| Email service | Gmail SMTP |
| Environment configuration | python-decouple |
| Database URL parsing | dj-database-url |
| Production application server | Gunicorn |
| Static file serving | WhiteNoise |
| Production media storage | Cloudinary |
| Hosting | Render |

---

## 3. Application Architecture

The application follows Django's Model-View-Template (MVT) architecture.

### Model

Models define the database structure and represent application data.

Location:

```text
AgricApp/models.py
```

### View

Views contain the application logic. They retrieve data, process requests, validate submissions and return rendered pages.

Location:

```text
AgricApp/views.py
```

### Template

Templates provide the HTML presentation layer.

The project uses a project-level `template` directory and Django application templates.

### URL configuration

URL configurations connect incoming HTTP requests to their corresponding views.

Files:

```text
Agric_Farm/urls.py
AgricApp/urls.py
```

---

## 4. Database Models

The application currently defines fifteen models.

### 4.1 Category

Stores agricultural categories.

Fields:
- `name`
- `slug`
- `description`

The slug is generated automatically from the category name when it is empty.

### 4.2 Guide

Stores agricultural educational guides.

Fields:
- `title`
- `slug`
- `short_description`
- `content`
- `image`
- `category`
- `created_at`

Relationship:

A Guide belongs to one Category. A Category can contain multiple Guides.

### 4.3 Technology

Stores agricultural technology information.

Fields:
- `title`
- `slug`
- `short_description`
- `feature_1`
- `feature_2`
- `feature_3`
- `content`
- `image`
- `created_at`

### 4.4 Service

Stores services offered by the platform.

Fields:
- `icon`
- `title`
- `description`
- `order`

Services are ordered using the `order` field.

### 4.5 Product

Stores crop and agricultural product information.

Fields:
- `name`
- `botanical_name`
- `category`
- `season`
- `soil_type`
- `planting_method`
- `water_requirement`
- `germination_time`
- `maturity_time`
- `harvest_method`
- `farming_tips`
- `benefit`
- `description`
- `image`
- `created_at`

A Product belongs to one Category.

### 4.6 Livestock

Stores livestock information.

Fields:
- `name`
- `category`
- `breed_types`
- `housing`
- `feeding`
- `breeding`
- `health_management`
- `products`
- `benefits`
- `description`
- `image`
- `created_at`

A Livestock record belongs to one Category.

### 4.7 ProductImage

Stores additional images for products and livestock.

Fields:
- `product`
- `livestock`
- `image`

Both foreign keys are optional.

The model uses the `gallery` related name to access additional images from Product and Livestock instances.

### 4.8 FarmerTip

Stores practical farming tips.

Fields:
- `title`
- `content`
- `image`
- `created_at`

### 4.9 BlogPost

Stores agricultural articles and blog posts.

Fields:
- `title`
- `excerpt`
- `content`
- `image_url`
- `slug`
- `created_at`

### 4.10 Testimonial

Stores testimonials.

Fields:
- `name`
- `role`
- `message`
- `rating`
- `image_url`
- `created_at`

### 4.11 ContactMessage

Stores messages submitted through the contact form.

Fields:
- `name`
- `email`
- `phone`
- `subject`
- `message`
- `created_at`
- `is_read`

The `is_read` field helps administrators track messages that have been reviewed.

### 4.12 Donation

Stores donation and transaction information.

Fields:
- `donor_name`
- `email`
- `amount`
- `anonymous`
- `monthly`
- `reference`
- `status`
- `created_at`

Donation status choices:

| Status | Meaning |
|---|---|
| pending | Payment has not been confirmed |
| paid | Payment has been confirmed |
| failed | Payment failed |

The transaction reference is unique.

The `amount_display` property formats the donation amount as Nigerian Naira.

The `monthly` field stores a monthly-donation selection. It does not independently implement recurring subscription billing.

### 4.13 SellerProfile

Stores marketplace seller information.

The model connects a seller profile to a Django user account.

Known marketplace functionality includes:
- Seller business information.
- Contact information.
- Location.
- Farm description.
- Profile image.
- Verification status.
- Creation and update timestamps.

Seller registration begins with a pending verification status.

### 4.14 MarketplaceListing

Stores agricultural product listings published by approved sellers.

The model connects marketplace listings to seller profiles and supports listing management through the seller dashboard.

Listings have status-based management, including active, pending, sold and inactive states.

### 4.15 ProductEnquiry

Stores enquiries submitted by potential buyers about marketplace listings.

Enquiries are associated with marketplace listings and support seller enquiry management.

Known enquiry workflow includes new, responded and closed enquiry states.

For exact field definitions and relationship options, refer to the current model implementation in `AgricApp/models.py`.

---

## 5. Database Relationships

The principal relationships include:

```text
Category
   |
   |----< Guide
   |
   |----< Product
   |
   |----< Livestock


Product
   |
   |----< ProductImage


Livestock
   |
   |----< ProductImage


User
   |
   |---- SellerProfile
                |
                |----< MarketplaceListing
                              |
                              |----< ProductEnquiry
```

The Category model has one-to-many relationships with Guide, Product and Livestock.

ProductImage can reference either a Product or Livestock record.

SellerProfile connects marketplace seller information to a Django user account. Marketplace listings belong to sellers, and enquiries relate to listings.

---

## 6. Application URL Structure

The main project URL configuration is located in:

```text
Agric_Farm/urls.py
```

It provides:
- Root redirection to `/farm/`.
- Django administration at `/admin/`.
- Application routes under `/farm/`.
- CKEditor 5 routes under `/ckeditor5/`.

### Main application routes

| Route | Purpose |
|---|---|
| `/farm/` | Homepage |
| `/farm/crop/<id>/` | Crop information |
| `/farm/about/` | About page |
| `/farm/services/` | Services |
| `/farm/livestock/` | Livestock listings |
| `/farm/livestock/<id>/` | Livestock details |
| `/farm/blog/` | Blog listing |
| `/farm/blog/<slug>/` | Blog details |
| `/farm/contact/` | Contact form |
| `/farm/search/` | Search functionality |
| `/farm/guides/` | Farming guides |
| `/farm/guides/<slug>/` | Guide details |
| `/farm/farm-technology/` | Technology listing |
| `/farm/farm-technology/<slug>/` | Technology details |
| `/farm/category/<slug>/` | Category listings |
| `/farm/login/` | User login |
| `/farm/signup/` | User registration |
| `/farm/logout/` | User logout |
| `/farm/donate/` | Donation form |
| `/farm/donation/verify/` | Manual payment verification |
| `/farm/paystack/webhook/` | Paystack webhook |
| `/farm/paystack/callback/` | Payment callback |
| `/farm/donate/success/` | Donation success page |
| `/farm/donate/failed/` | Donation failure page |
| `/farm/marketplace/` | Public marketplace |
| `/marketplace/seller/register/` | Seller registration |
| `/marketplace/seller/dashboard/` | Seller dashboard |
| `/marketplace/admin-dashboard/` | Marketplace administration |

The Django administration route is:

```text
/admin/
```

---

## 7. Application Views and Business Logic

The main application logic is in:

```text
AgricApp/views.py
```

### Homepage

The homepage retrieves agricultural content, including:
- Recently added products.
- Recent testimonials.
- Recent blog posts.
- Paid donation information.
- Agricultural category information.
- Donation totals and progress.

### Category listing

The category listing view:
- Retrieves a category using its slug.
- Retrieves products and livestock associated with that category.
- Supports text search.
- Supports season filtering.
- Supports soil filtering.
- Paginates crop results at twelve items per page.

### Search

The search view searches agricultural product and livestock information.

### Crop and livestock details

The detail views retrieve individual records and their additional gallery images.

### Guides and technology

The application provides listing and detail views for farming guides and agricultural technology.

### Authentication

The project uses Django's built-in User model and authentication framework.

The custom registration form collects:
- First name.
- Last name.
- Username.
- Email.
- Password.
- Password confirmation.

Successful registration automatically logs the user in.

### Contact messaging

The ContactForm is a ModelForm based on ContactMessage.

Submitted messages are saved to the database for administrator review.

### Marketplace

Marketplace functionality is provided through seller registration, seller profile management, seller approval, listing management and product enquiries.

The seller dashboard provides information about:
- Total listings.
- Active listings.
- Pending listings.
- Sold listings.
- Inactive listings.
- Total enquiries.
- New enquiries.
- Responded enquiries.
- Closed enquiries.
- Monthly enquiry activity.

Marketplace administration allows authorized administrators to review seller applications and approve or reject seller registrations.

---

## 8. Forms

Forms are defined in:

```text
AgricApp/forms.py
```

### ContactForm

A ModelForm connected to ContactMessage.

It collects the user's name, email, phone number, subject and message.

### CustomUserCreationForm

Extends Django's UserCreationForm.

It adds email, first name and last name fields while retaining Django's password validation.

### DonationForm

Handles donation input and validation.

The donation form includes donor information, email, amount, anonymous selection and monthly selection.

The configured donation amount has a minimum of ₦100 and a maximum of ₦10,000,000.

### Marketplace forms

Marketplace forms handle seller registration and marketplace listing submissions.

For exact form fields and validation rules, refer to the current implementation in `AgricApp/forms.py` and the marketplace views.

---

## 9. Django Administration

The administration configuration is defined in:

```text
AgricApp/admin.py
```

The application administration includes agricultural content, testimonials, contact messages and donation records.

Marketplace administration also provides seller approval and listing management through the marketplace administration interface.

### CKEditor 5

Custom ModelForms use CKEditor5Widget to provide rich-text editing for agricultural content.

The editor is configured in `settings.py`.

### Image inlines

ProductImageInline allows additional product images to be managed from the Product administration page.

LivestockImageInline allows additional livestock images to be managed from the Livestock administration page.

### Administration features

The admin configuration includes:
- Search fields.
- List displays.
- Filters.
- Ordering.
- Editable service ordering.
- Editable testimonial ratings.
- Contact message read-status management.
- Read-only donation transaction references.

---

## 10. Paystack Donation Integration

The donation workflow is implemented in `AgricApp/views.py`.

### Donation initialization

1. A visitor opens the donation page.
2. The visitor submits the donation form.
3. The application validates the submitted information.
4. A pending Donation record is created.
5. A unique transaction reference is generated.
6. The application sends a transaction initialization request to Paystack.
7. The visitor is redirected to Paystack's authorization URL.

The application sends the donation amount in kobo, as required by Paystack's transaction API.

### Payment callback

After payment, Paystack redirects the visitor to the configured callback URL.

The callback uses `verify_paystack_transaction()` to verify the transaction with Paystack before marking the donation as paid.

Verification checks the transaction status, exact reference, expected amount in kobo and NGN currency.

### Manual payment verification

The manual verification endpoint also uses `verify_paystack_transaction()`.

A donation is marked as paid only after the transaction passes the required checks.

### Webhook

The webhook endpoint:
- Accepts POST requests.
- Reads the `X-Paystack-Signature` header.
- Validates the signature using HMAC SHA512 and the Paystack secret key.
- Processes successful charge events.
- Uses `verify_paystack_transaction()` to verify the transaction.
- Updates the donation only after successful verification.

Donation updates use database transaction handling and row locking to help prevent duplicate processing.

Donor notifications are sent only when a donation is newly marked as paid.

### Payment mode

The deployed configuration uses Paystack test credentials.

Live payment processing is not enabled by this deployment setup. Any future production activation requires an authorized account holder to review and configure the payment provider's production account and credentials.

The monthly donation selection does not establish recurring subscription billing.

---

## 11. Email Configuration

The project uses Gmail SMTP.

Configuration is stored in `Agric_Farm/settings.py`.

Required environment variables:

```env
EMAIL_HOST_USER=your_email_address
EMAIL_HOST_PASSWORD=your_gmail_app_password
```

The system uses email for:
- Donor confirmation.
- Administrator donation notifications.
- Other configured application notifications.

Email notification helpers are designed to handle delivery errors without unnecessarily interrupting the main application workflow. Errors are logged when exceptions occur.

---

## 12. Static Files and Media Storage

FemAgro uses separate static file and media storage configurations.

### Static files

Static source files are maintained in:

```text
static/
```

The production static file backend is:

```python
whitenoise.storage.CompressedManifestStaticFilesStorage
```

Static files are collected during the deployment build:

```bash
python manage.py collectstatic --noinput
```

The resulting files are served through WhiteNoise.

### Media storage

Local development uses Django filesystem storage.

Production uses:

```python
cloudinary_storage.storage.MediaCloudinaryStorage
```

The Cloudinary storage configuration uses environment variables for:
- Cloud name.
- API key.
- API secret.

The production media backend is selected when `DEBUG=False`.

Cloudinary stores and serves uploaded agricultural images, including product, livestock, guide, technology and gallery images.

### Media migration

The original local media collection contained 542 files.

These files were migrated to Cloudinary using a dedicated management command with SHA-256 verification and a CSV migration report.

The final audit confirmed:
- 542 local media files.
- 542 unique report entries.
- 542 completed entries.
- No missing files.
- No reported conflicts or failures.

The original local media folder and backup were retained.

---

## 13. Database Configuration and Production Data

### Local database

During local development, FemAgro uses SQLite when no `DATABASE_URL` is configured.

### Production database

Production uses Neon PostgreSQL.

The database connection is configured through:

```env
DATABASE_URL=your_private_database_connection_url
```

The application parses this value through `dj-database-url`.

Production configuration:
- Requires `DATABASE_URL`.
- Uses PostgreSQL.
- Requires SSL.
- Uses a connection maximum age of 600 seconds.
- Disables server-side cursors.

Database credentials must remain private.

### Production content import

The initial production database schema was created by applying Django migrations.

The following public content was subsequently imported from local SQLite into Neon PostgreSQL:

| Model | Records |
|---|---:|
| Category | 11 |
| Guide | 11 |
| Technology | 10 |
| Product | 74 |
| Livestock | 37 |
| ProductImage | 404 |
| BlogPost | 7 |
| Testimonial | 3 |
| **Total** | **557** |

The import preserved original record IDs and foreign-key relationships.

The import used a guarded management command that:
- Required production configuration.
- Required PostgreSQL.
- Checked that destination tables were empty.
- Loaded the JSON fixture.
- Verified the final record counts.
- Used a database transaction to roll back an unsuccessful import.

User accounts, donations, contact messages, seller profiles, marketplace listings and product enquiries were intentionally excluded from the initial public-content import.

A production administrator account was subsequently created directly in the Neon database.

---

## 14. Environment Variables

The project uses python-decouple to read sensitive configuration.

### Local development variables

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django cryptographic secret |
| `DEBUG` | Development debug setting |
| `ALLOWED_HOSTS` | Allowed hostnames |
| `DATABASE_URL` | Optional database connection URL |
| `PAYSTACK_PUBLIC_KEY` | Paystack test public key |
| `PAYSTACK_SECRET_KEY` | Paystack test secret key |
| `EMAIL_HOST_USER` | Gmail account |
| `EMAIL_HOST_PASSWORD` | Gmail app password |
| `CLOUDINARY_CLOUD_NAME` | Cloudinary cloud name |
| `CLOUDINARY_API_KEY` | Cloudinary API key |
| `CLOUDINARY_API_SECRET` | Cloudinary API secret |

### Production variables

Production configuration is maintained privately in the Render environment settings.

Important variables include:
- `DEBUG`
- `SECRET_KEY`
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`
- `DATABASE_URL`
- `CLOUDINARY_CLOUD_NAME`
- `CLOUDINARY_API_KEY`
- `CLOUDINARY_API_SECRET`
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`
- `PAYSTACK_PUBLIC_KEY`
- `PAYSTACK_SECRET_KEY`

Production `DEBUG` must be set to `False`.

Never place actual credentials in source code, documentation or GitHub.

---

## 15. Logging and Error Handling

The project configures Django logging with console output for errors.

Logging covers:
- Django application errors.
- Request errors.
- Errors from `AgricApp.views`.

The production logging configuration uses a console handler, allowing errors to appear in the Render service logs.

Review the Render logs when diagnosing production errors.

The application also uses validation, database transactions and exception handling in relevant workflows, including payment verification and email notifications.

---

## 16. Security Considerations

The application includes:
- Environment-based secret configuration.
- Django password validation.
- CSRF middleware.
- HTTP-only session cookies.
- HTTP-only CSRF cookies.
- Clickjacking protection.
- Paystack webhook signature verification.
- Donation submission rate limiting.
- Duplicate donation submission checks.
- Production database SSL configuration.
- Restricted production host configuration.

### Production security practices

1. Keep `DEBUG=False`.
2. Use a strong production `SECRET_KEY`.
3. Restrict `ALLOWED_HOSTS` to trusted hostnames.
4. Configure trusted HTTPS origins.
5. Keep database and API credentials private.
6. Review cookie security settings.
7. Protect administrator accounts.
8. Maintain database backups.
9. Monitor application errors.
10. Keep payment processing in test mode until appropriately authorized and reviewed.
11. Never commit `.env` files or database connection strings.

Run:

```bash
python manage.py check --deploy
```

Review any deployment warnings before considering the security review complete.

---

## 17. Running and Maintaining the Project

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Apply migrations:

```bash
python manage.py migrate
```

Create an administrator:

```bash
python manage.py createsuperuser
```

Run the development server:

```bash
python manage.py runserver
```

Run system checks:

```bash
python manage.py check
```

Run tests:

```bash
python manage.py test
```

Check migration state:

```bash
python manage.py showmigrations
```

Collect static files:

```bash
python manage.py collectstatic --noinput
```

Check for missing migrations:

```bash
python manage.py makemigrations --check
```

---

## 18. Production Deployment Architecture

FemAgro is deployed using the following services:

### Render

Hosts the Django web application.

Live URL:

https://femagro-project.onrender.com

Build command:

```bash
pip install -r requirements.txt && python manage.py collectstatic --noinput
```

Current start command:

```bash
python manage.py migrate --noinput && gunicorn Agric_Farm.wsgi:application
```

### Neon

Provides the production PostgreSQL database.

The application connects using the private `DATABASE_URL` environment variable.

### Cloudinary

Provides production image and media storage.

The application uses `MediaCloudinaryStorage` when `DEBUG=False`.

### GitHub

Stores the project source code.

Repository:

https://github.com/walepython/FemAgro_project

### Deployment considerations

- Render Free services may sleep after inactivity.
- Free hosting plans have resource and usage limitations.
- Database and media storage plans have their own quotas.
- Keep backups of important content and database records.
- Review provider limits before increasing traffic or storage requirements.

---

## 19. Testing

The project has a Django test suite.

The previously completed local test run reported:

```text
Found 12 test(s).

Ran 12 tests

OK
```

This confirms that the 12 tests passed in that test run. It does not replace testing the production environment.

Production workflows should also be checked manually, including:
- Homepage and navigation.
- Agricultural content pages.
- Image loading.
- User login and registration.
- Administrator login.
- Seller registration.
- Seller approval.
- Listing creation.
- Public marketplace listings.
- Buyer enquiries.
- Donation test-mode behaviour.

---

## 20. Future Development Opportunities

Potential future improvements include:
- Agricultural weather information.
- Crop recommendation features.
- Improved agricultural search.
- User profiles and saved farming resources.
- Marketplace analytics.
- Enhanced buyer-seller communication.
- Mobile application API endpoints.
- Automated database backup procedures.
- Improved payment reconciliation.
- Recurring donations, if a suitable subscription workflow is implemented.

---

## 21. Repository

GitHub:

https://github.com/walepython/FemAgro_project

---

**Documentation status:** Updated to reflect the current FemAgro application architecture, production hosting arrangement, database, media storage, marketplace and initial public-content migration. Always verify model fields, routes and configuration against the current source code when making future changes.