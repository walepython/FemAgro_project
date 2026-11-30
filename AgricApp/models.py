from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from django.utils.text import slugify
import uuid
# Create your models here.



class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField( blank=True)
    description = models.TextField()

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

class Guide(models.Model):
    title = models.CharField(max_length=300)
    slug = models.SlugField(unique=True, blank=True)

    short_description = models.TextField()

    content = models.TextField()

    image = models.ImageField(
        upload_to='guides/',
        blank=True,
        null=True
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='guides'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class Technology(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True, blank=True)

    short_description = models.TextField()

    feature_1 = models.CharField(max_length=255)
    feature_2 = models.CharField(max_length=255)
    feature_3 = models.CharField(max_length=255)

    content = models.TextField()

    image = models.ImageField(upload_to='technology/')

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title

class Service(models.Model):
    icon = models.CharField(max_length=100)
    title = models.CharField(max_length=200)
    description = models.TextField()
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.title

class Product(models.Model):
    name = models.CharField(max_length=100)
    botanical_name = models.CharField(max_length=100,blank=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    season = models.TextField(blank=True)
    soil_type = models.TextField(blank=True)
    planting_method = models.TextField(blank=True)
    water_requirement = models.TextField(blank=True)
    germination_time = models.TextField(blank=True)
    maturity_time = models.TextField(blank=True)
    harvest_method = models.TextField(blank=True)
    farming_tips = models.TextField(blank=True)
    benefit = models.TextField(blank=True)
    description = models.TextField(blank=True)

    image = models.ImageField(upload_to='products/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Livestock(models.Model):
    name = models.CharField(max_length=100)
    category = models.ForeignKey('Category', on_delete=models.CASCADE)

    breed_types = models.TextField(blank=True)
    housing = models.TextField(blank=True)
    feeding = models.TextField(blank=True)
    breeding = models.TextField(blank=True)
    health_management = models.TextField(blank=True)

    products = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    description = models.TextField(blank=True)

    image = models.ImageField(upload_to='livestock/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class ProductImage(models.Model):
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="gallery",
        null=True,
        blank=True
    )
    livestock = models.ForeignKey(
        Livestock,
        on_delete=models.CASCADE,
        related_name="gallery",
        null=True,
        blank=True
    )
    image = models.ImageField(upload_to="products/gallery/")

    def __str__(self):
        if self.product:
            return f"Product Image - {self.product.name}"
        elif self.livestock:
            return f"Livestock Image - {self.livestock.name}"
        return "Image"

class FarmerTip(models.Model):
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    image = models.ImageField(upload_to="tips/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class BlogPost(models.Model):
    title = models.CharField(max_length=300)
    excerpt = models.TextField()
    content = models.TextField(blank=True)
    image_url = models.URLField(blank=True)
    slug = models.SlugField(unique=True, max_length=300,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

class Testimonial(models.Model):
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    message = models.TextField()
    rating = models.PositiveSmallIntegerField(default=5)
    image_url = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.role}"

class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    subject = models.CharField(max_length=300)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.subject}"


class Donation(models.Model):

    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('paid', 'Paid'),
        ('failed', 'Failed'),
    )

    donor_name = models.CharField(max_length=200, blank=True)
    email = models.EmailField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    anonymous = models.BooleanField(default=False)
    monthly = models.BooleanField(default=False)
    reference = models.CharField(max_length=100, unique=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Donation - {self.reference}"

    @property
    def amount_display(self):
        return f"₦{self.amount:,.2f}"

class SellerProfile(models.Model):

    VERIFICATION_STATUS = [
        ('pending', 'Pending Review'),
        ('verified', 'Verified'),
        ('rejected', 'Rejected'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='seller_profile'
    )

    business_name = models.CharField(max_length=150)

    phone_number = models.CharField(max_length=30)

    location = models.CharField(max_length=200)

    farm_description = models.TextField(blank=True)

    profile_image = models.ImageField(
        upload_to='seller_profiles/',
        blank=True,
        null=True
    )

    verification_status = models.CharField(
        max_length=20,
        choices=VERIFICATION_STATUS,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.business_name} - {self.user.username}"

class MarketplaceListing(models.Model):

    LISTING_STATUS = [
        ('pending', 'Pending Review'),
        ('active', 'Approved / Active'),
        ('rejected', 'Rejected'),
        ('sold', 'Sold'),
        ('inactive', 'Inactive'),
    ]

    UNIT_CHOICES = [
        ('kg', 'Kilogram'),
        ('gram', 'Gram'),
        ('bag', 'Bag'),
        ('crate', 'Crate'),
        ('tonne', 'Tonne'),
        ('piece', 'Piece'),
        ('litre', 'Litre'),
        ('bunch', 'Bunch'),
        ('other', 'Other'),
    ]

    seller = models.ForeignKey(
        SellerProfile,
        on_delete=models.CASCADE,
        related_name='listings'
    )

    title = models.CharField(max_length=200)

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name='marketplace_listings'
    )

    description = models.TextField()

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )

    quantity_available = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        validators=[MinValueValidator(Decimal('0.001'))]
    )

    unit = models.CharField(
        max_length=20,
        choices=UNIT_CHOICES,
        default='kg'
    )

    location = models.CharField(max_length=200)

    image = models.ImageField(
        upload_to='marketplace/listings/',
        blank=True,
        null=True
    )

    status = models.CharField(
        max_length=20,
        choices=LISTING_STATUS,
        default='pending'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Marketplace Listing'
        verbose_name_plural = 'Marketplace Listings'

    def __str__(self):
        return self.title

class ProductEnquiry(models.Model):

    ENQUIRY_STATUS = [
        ('new', 'New'),
        ('responded', 'Responded'),
        ('closed', 'Closed'),
    ]

    listing = models.ForeignKey(
        MarketplaceListing,
        on_delete=models.CASCADE,
        related_name='enquiries'
    )

    buyer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='product_enquiries'
    )

    buyer_name = models.CharField(max_length=150)

    buyer_email = models.EmailField()

    buyer_phone = models.CharField(max_length=30)

    message = models.TextField()

    status = models.CharField(
        max_length=20,
        choices=ENQUIRY_STATUS,
        default='new'
    )

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Product Enquiry'
        verbose_name_plural = 'Product Enquiries'

    def __str__(self):
        return f"{self.buyer_name} - {self.listing.title}"