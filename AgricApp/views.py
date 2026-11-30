from django.http import HttpResponse
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.views.generic import TemplateView, FormView
from .models import FarmerTip, Guide, Livestock, ProductImage, SellerProfile, Service, Product, Technology, Testimonial, BlogPost,Category, Donation,MarketplaceListing,ProductEnquiry,ContactMessage
from .forms import ContactForm, CustomUserCreationForm, DonationForm, SellerProfileForm, MarketplaceListingForm, ProductEnquiryForm
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.db.models.functions import TruncMonth
from datetime import date
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.utils import timezone
from requests.exceptions import ConnectionError, Timeout, RequestException
from django.core.mail import send_mail
from django.core.cache import cache
import json
from django.db.models import Sum
import uuid
import requests
import hashlib
import hmac
import logging
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import get_user_model
from django.core.paginator import Paginator
import csv
from django.utils.encoding import smart_str
# Create your views here.

def home(request):
    goal = 1000000
    total = _get_total()
    percentage = min((total / goal) * 100, 100)

    featured_products = Product.objects.all().order_by('-created_at')[:4]
    testimony = Testimonial.objects.all().order_by('-created_at')[:3]
    blog_posts = BlogPost.objects.all().order_by('-created_at')[:3]

    supporters = (
        Donation.objects
        .filter(status='paid')
        .order_by('-created_at')[:6]
    )

    return render(request, 'home.html', {
        'annual_count': Product.objects.filter(
            category__slug='annual-crops'
        ).count(),

        'cash_count': Product.objects.filter(
            category__slug='cash-crops'
        ).count(),

        'livestock_count': Livestock.objects.filter(
            category__slug='livestock'
        ).count(),

        'veg_count': Product.objects.filter(
            category__slug='vegetables'
        ).count(),

        'fruit_count': Product.objects.filter(
            category__slug='fruits'
        ).count(),

        'tree_count': Product.objects.filter(
            category__slug='tree-crops'
        ).count(),

        'poultry_count': Livestock.objects.filter(
            category__slug='poultry'
        ).count(),

        'aqua_count': Product.objects.filter(
            category__slug='aquaculture'
        ).count(),

        'featured_products': featured_products,
        'testimonials': testimony,
        'blog_posts': blog_posts,

        'total': total,
        'goal': goal,
        'percentage': percentage,
        'supporters': supporters,
    })


# def modern_farming_technology(request):
#     return render(request, 'farming_technology.html')


def crop_list(request):
    crops = Product.objects.all()

    season = request.GET.get('season')
    soil = request.GET.get('soil')

    if season:
        crops = crops.filter(season__icontains=season)

    if soil:
        crops = crops.filter(soil_type__icontains=soil)

    context = {
        "crops": crops
    }

    return render(request, "crop_list.html", context)

def livestock_list(request):
    livestock = Livestock.objects.all()
    return render(request, "livestock_list.html", {"livestock": livestock})

def livestock_detail(request, id):
    animal = get_object_or_404(Livestock, id=id)
    images = ProductImage.objects.filter(livestock=animal)
    return render(request, "livestock_detail.html", {"animal": animal,"image":images})

def crop_detail(request, id):
    crop = get_object_or_404(Product, id=id)
    images = ProductImage.objects.filter(product=crop)
    print(images)
    return render(request, "crop_detail.html", {"crop": crop,"image":images})


# def category_list(request, slug):
#     category = get_object_or_404(Category, slug=slug)
#     products = Product.objects.filter(category=category)
#     return render(request, 'category_list.html', {
#         'category': category,
#         'products': products,
#         'active_category': slug,   # <-- this highlights the active tab
#     })

def category_list(request, slug):

    category = get_object_or_404(Category, slug=slug)

    # Start with all products in this category
    crops = Product.objects.filter(category=category).order_by('name')
    livestock = Livestock.objects.filter(category=category)

    # ── Text search ──────────────────────────────────────────
    q = request.GET.get('q', '').strip()
    if q:
        crops = crops.filter(
            Q(name__icontains=q) |
            Q(botanical_name__icontains=q) |
            Q(description__icontains=q)
        )

    # ── Season filter ─────────────────────────────────────────
    season = request.GET.get('season', '').strip()
    if season:
        crops = crops.filter(season__icontains=season)

    # ── Soil filter ───────────────────────────────────────────
    soil = request.GET.get('soil', '').strip()
    if soil:
        crops = crops.filter(soil_type__icontains=soil)

    # ── Pagination ────────────────────────────────────────────
    paginator = Paginator(crops, 12)
    page_number = request.GET.get('page', 1)
    page_obj = paginator.get_page(page_number)

    return render(request, 'category_list.html', {
        'category': category,
        'livestock': livestock,
        'crops': page_obj,
        'active_category': slug,
        'q': q,
        'selected_season': season,
        'selected_soil': soil,
    })



def search(request):
    q = request.GET.get('q', '').strip()

    products   = []
    livestock  = []
    aquaculture = []

    if q:
        products = Product.objects.filter(
            Q(name__icontains=q) |
            Q(description__icontains=q)
        ).select_related('category')

        livestock   = Livestock.objects.filter(
            Q(name__icontains=q) |
            Q(description__icontains=q)
        ).select_related('category')

        aquaculture = Livestock.objects.filter(
            Q(name__icontains=q) |
            Q(description__icontains=q)
        ).select_related('category')

    total = len(products) + len(livestock) + len(aquaculture)

    return render(request, 'search.html', {
        'query':      q,
        'products':   products,
        'livestock':  livestock,
        'aquaculture': aquaculture,
        'total':      total,
    })


def tips_list(request):
    tips = FarmerTip.objects.all().order_by("-created_at")
    return render(request, "tips.html", {"tips": tips})

# You could later integrate weather APIs like:
#OpenWeather API
#WeatherStack API
def recommended_crops(season):
    if season == "rainy":
        return Product.objects.filter(season__icontains="rainy")
    else:
        return Product.objects.filter(season__icontains="dry")

def crop_recommendation(request):

    soil = request.GET.get("soil")

    crops = Product.objects.filter(soil_type__icontains=soil)

    return render(request, "recommendation.html", {
        "crops": crops,
        "soil": soil
    })

def blog_list(request):

    featured_post = BlogPost.objects.first()

    recent_posts = BlogPost.objects.exclude(
        id=featured_post.id
    )[:6] if featured_post else BlogPost.objects.all()[:6]

    context = {
        'featured_post': featured_post,
        'recent_posts': recent_posts,
    }

    return render(request, 'blog.html', context)


def blog_detail(request, slug):

    post = get_object_or_404(BlogPost, slug=slug)

    related_posts = BlogPost.objects.exclude(
        id=post.id
    )[:3]

    context = {
        'post': post,
        'related_posts': related_posts,
    }

    return render(request, 'blog_detail.html', context)

class AboutView(TemplateView):
    template_name = 'about.html'


class ContactView(FormView):
    template_name = 'contact.html'
    form_class = ContactForm
    success_url = '/contact/'

    def form_valid(self, form):
        form.save()
        messages.success(self.request, 'Your message has been sent successfully!')
        return super().form_valid(form)


class ServicesView(TemplateView):
    template_name = 'services.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['services'] = Service.objects.all()
        return context

def guides(request):
    cat_slug = request.GET.get('cat', '')

    all_guides = Guide.objects.select_related('category').all()

    if cat_slug:
        all_guides = all_guides.filter(category__slug=cat_slug)

    featured   = Guide.objects.select_related('category').first()
    categories = Category.objects.all()

    return render(request, 'guide.html', {
        'guides':     all_guides,
        'featured':   featured,
        'categories': categories,
        'active_cat': cat_slug,
        'total':      Guide.objects.count(),
    })

def guide_detail(request, slug):
    guide      = get_object_or_404(Guide, slug=slug)
    more       = Guide.objects.exclude(slug=slug)\
                              .filter(category=guide.category)[:3]
    return render(request, 'guide_details.html', {
        'guide': guide,
        'more':  more,
    })

def farm_technology(request):
    technologies = Technology.objects.all()

     # Debug prints
    print(f"Number of technologies: {technologies.count()}")
    for tech in technologies:
        print(f"Tech: {tech.title}, Image exists: {bool(tech.image)}")
        print(f"Image URL: {tech.image.url if tech.image else 'No image'}")


    context = {
        'technologies': technologies
    }

    return render( request, 'farming_technology.html', context
    )

def technology_detail(request, slug):
    technology = get_object_or_404(Technology, slug=slug)

    related = Technology.objects.exclude(id=technology.id)[:3]

    return render( request,'farm_tech_detail.html',
        {
            'technology': technology,
            'related': related
        }
    )


def login_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            # AuthenticationForm has already authenticated the user.
            user = form.get_user()

            login(request, user)

            messages.success(
                request,
                f'Welcome back, {user.username}!'
            )
            if user.is_staff:
                return redirect('custom_admin_dashboard')

            return redirect('home')

        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()

    return render(request, 'login.html', {'form': form})



def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Welcome, {user.username}!')
            return redirect('home')
    else:
        form = CustomUserCreationForm()
    return render(request, 'signup.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')

logger = logging.getLogger(__name__)


@login_required
def seller_register(request):

    # Check whether this user already has a seller profile
    if SellerProfile.objects.filter(user=request.user).exists():
        messages.info(
            request,
            'You already have a seller profile.'
        )
        return redirect('seller_dashboard')

    if request.method == 'POST':
        form = SellerProfileForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            seller = form.save(commit=False)

            seller.user = request.user
            seller.verification_status = 'pending'

            seller.save()

            messages.success(
                request,
                'Your seller application was submitted successfully. '
                'Please wait for verification.'
            )

            return redirect('seller_dashboard')

    else:
        form = SellerProfileForm()

    return render(
        request,
        'marketplace/seller_register.html',
        {'form': form}
    )



@login_required
def seller_dashboard(request):
    seller = get_object_or_404(
        SellerProfile,
        user=request.user
    )

    # All seller listings
    all_listings = seller.listings.all()

    # Filterable listings for the table
    listings = all_listings.select_related('category')

    # Read search and filter values
    search_query = request.GET.get('q', '').strip()
    category_id = request.GET.get('category', '').strip()
    status_filter = request.GET.get('status', '').strip()

    # Search by product title
    if search_query:
        listings = listings.filter(
            title__icontains=search_query
        )

    # Filter by category
    if category_id.isdigit():
        listings = listings.filter(
            category_id=int(category_id)
        )

    # Only allow recognised statuses
    allowed_statuses = {
        'pending',
        'active',
        'rejected',
        'sold',
        'inactive'
    }

    if status_filter in allowed_statuses:
        listings = listings.filter(
            status=status_filter
        )

    # Dashboard statistics use all listings,
    # not just the filtered results.
    total_listings = all_listings.count()
    active_listings = all_listings.filter(status='active').count()
    pending_listings = all_listings.filter(status='pending').count()
    sold_listings = all_listings.filter(status='sold').count()
    inactive_listings = all_listings.filter(status='inactive').count()


    # Paginate filtered listings
    paginator = Paginator(listings, 10)

    page_number = request.GET.get('page')

    page_obj = paginator.get_page(page_number)

    # Only the current page's listings go to the template
    listings = page_obj.object_list


    # Seller enquiries
    enquiries = ProductEnquiry.objects.filter(
        listing__seller=seller
    ).select_related(
        'listing',
        'buyer'
    ).order_by('-created_at')


    total_enquiries = enquiries.count()

    new_enquiries = enquiries.filter(status='new').count()
    responded_enquiries = enquiries.filter(status='responded').count()
    closed_enquiries = enquiries.filter(status='closed').count()

    # Calculate enquiry percentages safely
    if total_enquiries > 0:
        new_enquiries_percentage = round(
            (new_enquiries / total_enquiries) * 100, 1
        )

        responded_enquiries_percentage = round(
            (responded_enquiries / total_enquiries) * 100, 1
        )

        closed_enquiries_percentage = round(
            (closed_enquiries / total_enquiries) * 100, 1
        )
    else:
        new_enquiries_percentage = 0
        responded_enquiries_percentage = 0
        closed_enquiries_percentage = 0

        # Monthly enquiries for the last six calendar months
    current_month = timezone.localdate().replace(day=1)
    chart_months = []

    for offset in range(5, -1, -1):
        month_index = current_month.year * 12 + current_month.month - 1 - offset
        year, month_number = divmod(month_index, 12)
        month_number += 1

        month_date = date(year, month_number, 1)

        chart_months.append({
            'key': month_date.strftime('%Y-%m'),
            'label': month_date.strftime('%b %Y'),
        })

    first_month = date(
        int(chart_months[0]['key'][:4]),
        int(chart_months[0]['key'][5:]),
        1,
    )

    monthly_enquiry_rows = (
        enquiries
        .filter(created_at__date__gte=first_month)
        .annotate(month=TruncMonth('created_at'))
        .values('month')
        .annotate(total=Count('id'))
        .order_by('month')
    )

    monthly_enquiry_counts = {
        row['month'].strftime('%Y-%m'): row['total']
        for row in monthly_enquiry_rows
    }

    chart_labels = [month['label'] for month in chart_months]
    chart_values = [
        monthly_enquiry_counts.get(month['key'], 0)
        for month in chart_months
    ]

    context = {
        'seller': seller,
        'listings': listings,
        'categories': Category.objects.all().order_by('name'),

        'search_query': search_query,
        'selected_category': category_id,
        'selected_status': status_filter,

        'total_listings': total_listings,
        'active_listings': active_listings,
        'pending_listings': pending_listings,
        'sold_listings': sold_listings,
        'inactive_listings': inactive_listings,

        'total_enquiries': total_enquiries,
        'enquiries': enquiries,
        'new_enquiries': new_enquiries,
        'responded_enquiries': responded_enquiries,
        'closed_enquiries': closed_enquiries,
        'page_obj': page_obj,
        'new_enquiries_percentage': new_enquiries_percentage,
        'responded_enquiries_percentage': responded_enquiries_percentage,
        'closed_enquiries_percentage': closed_enquiries_percentage,
        'chart_labels': chart_labels,
        'chart_values': chart_values,
    }

    return render(
        request,
        'marketplace/seller_dashboard.html',
        context
    )

@login_required
def update_enquiry_status(request, enquiry_id):
    if request.method != 'POST':
        return redirect('seller_dashboard')

    seller = get_object_or_404(
        SellerProfile,
        user=request.user
    )

    # Only allow this seller to update enquiries for their own listings
    enquiry = get_object_or_404(
        ProductEnquiry,
        id=enquiry_id,
        listing__seller=seller
    )

    allowed_statuses = {'responded', 'closed', 'new'}
    new_status = request.POST.get('status', '').strip()

    if new_status not in allowed_statuses:
        messages.error(request, 'Invalid enquiry status.')
        return redirect('seller_dashboard')

    enquiry.status = new_status
    enquiry.save(update_fields=['status', 'updated_at'])

    messages.success(request, 'Enquiry status updated.')
    return redirect('seller_dashboard')


@login_required
def export_seller_enquiries(request):
    # Get the logged-in seller's profile
    seller = get_object_or_404(
        SellerProfile,
        user=request.user
    )

    # Retrieve only enquiries belonging to this seller
    enquiries = ProductEnquiry.objects.filter(
        listing__seller=seller
    ).select_related(
        'listing'
    ).order_by('-created_at')

    # Create CSV response
    response = HttpResponse(
        content_type='text/csv; charset=utf-8'
    )

    response['Content-Disposition'] = (
        'attachment; filename="femagro_buyer_enquiries.csv"'
    )

    response.write('\ufeff')

    writer = csv.writer(response)

    # CSV headings
    writer.writerow([
        'Product',
        'Buyer Name',
        'Buyer Email',
        'Buyer Phone',
        'Enquiry Message',
        'Status',
        'Date Received'
    ])

    # Export enquiry records
    for enquiry in enquiries:
        writer.writerow([
            enquiry.listing.title,
            enquiry.buyer_name,
            enquiry.buyer_email,
            enquiry.buyer_phone,
            enquiry.message,
            enquiry.status,
            timezone.localtime(enquiry.created_at).strftime(
                '%Y-%m-%d %H:%M'
            ) if enquiry.created_at else ''
        ])

    return response


@staff_member_required
def custom_admin_dashboard(request):
    User = get_user_model()

    context = {
        'total_users': User.objects.count(),
        'total_sellers': SellerProfile.objects.count(),
        'pending_sellers': SellerProfile.objects.filter(
            verification_status='pending'
        ).count(),
        'verified_sellers': SellerProfile.objects.filter(
            verification_status='verified'
        ).count(),
        'total_listings': MarketplaceListing.objects.count(),
        'pending_listings': MarketplaceListing.objects.filter(
            status='pending'
        ).count(),
        'active_listings': MarketplaceListing.objects.filter(
            status='active'
        ).count(),
        'total_enquiries': ProductEnquiry.objects.count(),
        'new_enquiries': ProductEnquiry.objects.filter(
            status='new'
        ).count(),
        'total_donations': Donation.objects.count(),
        'total_categories': Category.objects.count(),
        'total_guides': Guide.objects.count(),
        'total_technologies': Technology.objects.count(),
        'total_services': Service.objects.count(),
        'total_crop_products': Product.objects.count(),
        'total_livestock': Livestock.objects.count(),
        'total_product_images': ProductImage.objects.count(),
        'total_farmer_tips': FarmerTip.objects.count(),
        'total_blog_posts': BlogPost.objects.count(),
        'total_testimonials': Testimonial.objects.count(),
        'total_contact_messages': ContactMessage.objects.count(),
    }

    return render(
        request,
        'marketplace/admin_dashboard.html',
        context
    )


def marketplace_home(request):
    listings = MarketplaceListing.objects.filter(
        status='active',
        seller__verification_status='verified'
    ).select_related(
        'seller',
        'category'
    ).order_by('-created_at')

    context = {
        'listings': listings,
        'total_listings': listings.count(),
    }

    return render(
        request,
        'marketplace/marketplace_home.html',
        context
    )


def marketplace_product_detail(request, listing_id):
    listing = get_object_or_404(
        MarketplaceListing.objects.select_related(
            'seller',
            'category'
        ),
        id=listing_id,
        status='active',
        seller__verification_status='verified'
    )

    form = ProductEnquiryForm()

    if request.method == 'POST':
        form = ProductEnquiryForm(request.POST)

        if form.is_valid():
            enquiry = form.save(commit=False)
            enquiry.listing = listing

            if request.user.is_authenticated:
                enquiry.buyer = request.user

            enquiry.save()

            messages.success(
                request,
                'Your enquiry has been sent successfully. '
                'The farmer can now review your message.'
            )

            return redirect(
                'marketplace_product_detail',
                listing_id=listing.id
            )

    context = {
        'listing': listing,
        'form': form,
    }

    return render(
        request,
        'marketplace/product_detail.html',
        context
    )


@staff_member_required
def marketplace_admin_management(request):
    pending_sellers = SellerProfile.objects.filter(
        verification_status='pending'
    ).select_related(
        'user'
    ).order_by('-created_at')

    pending_listings = MarketplaceListing.objects.filter(
        status='pending'
    ).select_related(
        'seller',
        'seller__user',
        'category'
    ).order_by('-created_at')

    active_listings = MarketplaceListing.objects.filter(
        status='active'
    ).select_related(
        'seller',
        'category'
    ).order_by('-created_at')


    inactive_listings = MarketplaceListing.objects.filter(
        status='inactive',
        seller__verification_status='verified'
    ).select_related(
        'seller',
        'category'
    ).order_by('-updated_at')


    context = {
        'pending_sellers': pending_sellers,
        'pending_listings': pending_listings,
        'active_listings': active_listings,
        'pending_sellers_count': pending_sellers.count(),
        'pending_listings_count': pending_listings.count(),
        'active_listings_count': active_listings.count(),
        'inactive_listings': inactive_listings,
        'inactive_listings_count': inactive_listings.count(),
    }

    return render(
        request,
        'marketplace/admin_marketplace_management.html',
        context
    )



@login_required
def create_marketplace_listing(request):
    seller = get_object_or_404(
        SellerProfile,
        user=request.user
    )

    # Only verified sellers can publish product listings.
    if seller.verification_status != 'verified':
        messages.warning(
            request,
            'Your seller account must be verified before you can add products.'
        )
        return redirect('seller_dashboard')

    if request.method == 'POST':
        form = MarketplaceListingForm(
            request.POST,
            request.FILES
        )

        if form.is_valid():
            listing = form.save(commit=False)
            listing.seller = seller
            listing.status = 'pending'
            listing.save()

            messages.success(
                request,
                'Your product listing has been submitted for approval.'
            )

            return redirect('seller_dashboard')

    else:
        form = MarketplaceListingForm()

    return render(
        request,
        'marketplace/create_listing.html',
        {'form': form}
    )


@login_required
def edit_marketplace_listing(request, listing_id):
    seller = get_object_or_404(
        SellerProfile,
        user=request.user
    )

    # Only the listing's owner can edit it
    listing = get_object_or_404(
        MarketplaceListing,
        id=listing_id,
        seller=seller
    )

    if request.method == 'POST':
        form = MarketplaceListingForm(
            request.POST,
            request.FILES,
            instance=listing
        )

        if form.is_valid():
            updated_listing = form.save(commit=False)
            updated_listing.status = 'pending'
            updated_listing.save()

            messages.success(
                request,
                'Your listing was updated and sent for admin review.'
            )
            return redirect('seller_dashboard')
    else:
        form = MarketplaceListingForm(instance=listing)

    return render(
        request,
        'marketplace/edit_listing.html',
        {
            'form': form,
            'listing': listing,
        }
    )


@login_required
def update_seller_listing_status(request, listing_id):
    if request.method != 'POST':
        return redirect('seller_dashboard')

    seller = get_object_or_404(
        SellerProfile,
        user=request.user
    )

    listing = get_object_or_404(
        MarketplaceListing,
        id=listing_id,
        seller=seller
    )

    if seller.verification_status != 'verified':
        messages.error(
            request,
            'Your seller account must be verified to manage listings.'
        )
        return redirect('seller_dashboard')

    new_status = request.POST.get('status', '').strip()

    # An active listing can be sold or deactivated.
    if listing.status == 'active' and new_status in ['sold', 'inactive']:
        listing.status = new_status

    # A previously deactivated listing can be reactivated.
    elif listing.status == 'inactive' and new_status == 'active':
        listing.status = 'active'

    else:
        messages.error(
            request,
            'This listing status change is not allowed.'
        )
        return redirect('seller_dashboard')

    listing.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        f'Your listing "{listing.title}" status was updated successfully.'
    )

    return redirect('seller_dashboard')



@staff_member_required
def approve_seller(request, seller_id):
    if request.method != 'POST':
        return redirect('marketplace_admin_management')

    seller = get_object_or_404(SellerProfile, id=seller_id)

    if seller.verification_status != 'pending':
        messages.warning(
            request,
            'This seller application is no longer pending.'
        )
        return redirect('marketplace_admin_management')

    seller.verification_status = 'verified'
    seller.save(update_fields=['verification_status', 'updated_at'])

    messages.success(
        request,
        f'{seller.business_name} has been verified successfully.'
    )

    return redirect('marketplace_admin_management')

@staff_member_required
def approve_listing(request, listing_id):
    if request.method != 'POST':
        return redirect('marketplace_admin_management')

    listing = get_object_or_404(MarketplaceListing, id=listing_id)

    if listing.status != 'pending':
        messages.warning(
            request,
            'This product listing is no longer pending.'
        )
        return redirect('marketplace_admin_management')

    if listing.seller.verification_status != 'verified':
        messages.warning(
            request,
            'The seller must be verified before this listing can be approved.'
        )
        return redirect('marketplace_admin_management')

    listing.status = 'active'
    listing.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        f'{listing.title} has been approved and is now active.'
    )

    return redirect('marketplace_admin_management')


@staff_member_required
def reject_listing(request, listing_id):
    if request.method != 'POST':
        return redirect('marketplace_admin_management')

    listing = get_object_or_404(MarketplaceListing, id=listing_id)

    if listing.status != 'pending':
        messages.warning(
            request,
            'This product listing is no longer pending.'
        )
        return redirect('marketplace_admin_management')

    listing.status = 'rejected'
    listing.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        f'{listing.title} has been rejected.'
    )

    return redirect('marketplace_admin_management')


@staff_member_required
def deactivate_listing(request, listing_id):
    if request.method != 'POST':
        return redirect('marketplace_admin_management')

    listing = get_object_or_404(MarketplaceListing, id=listing_id)

    if listing.status != 'active':
        messages.warning(
            request,
            'Only active listings can be deactivated.'
        )
        return redirect('marketplace_admin_management')

    listing.status = 'inactive'
    listing.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        f'{listing.title} has been deactivated.'
    )

    return redirect('marketplace_admin_management')


@staff_member_required
def reactivate_listing(request, listing_id):
    if request.method != 'POST':
        return redirect('marketplace_admin_management')

    listing = get_object_or_404(
        MarketplaceListing,
        id=listing_id
    )

    if listing.status != 'inactive':
        messages.warning(
            request,
            'Only inactive listings can be reactivated.'
        )
        return redirect('marketplace_admin_management')

    if listing.seller.verification_status != 'verified':
        messages.warning(
            request,
            'This seller must be verified before the listing can be reactivated.'
        )
        return redirect('marketplace_admin_management')

    listing.status = 'active'
    listing.save(update_fields=['status', 'updated_at'])

    messages.success(
        request,
        f'{listing.title} has been reactivated successfully.'
    )

    return redirect('marketplace_admin_management')


@staff_member_required
def reject_seller(request, seller_id):
    if request.method != 'POST':
        return redirect('marketplace_admin_management')

    seller = get_object_or_404(SellerProfile, id=seller_id)

    if seller.verification_status != 'pending':
        messages.warning(
            request,
            'This seller application is no longer pending.'
        )
        return redirect('marketplace_admin_management')

    seller.verification_status = 'rejected'
    seller.save(update_fields=['verification_status', 'updated_at'])

    messages.success(
        request,
        f'{seller.business_name} application has been rejected.'
    )

    return redirect('marketplace_admin_management')


# ── Rate limiting helper ───────────────────────────
def is_rate_limited(ip, limit=5, window=300):
    """
    Block IP if it submits more than `limit`
    donations within `window` seconds.
    """
    key   = f'donate_ratelimit_{ip}'
    count = cache.get(key, 0)

    if count >= limit:
        return True

    cache.set(key, count + 1, timeout=window)
    return False


# ── Get real IP ────────────────────────────────────
def get_client_ip(request):
    forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if forwarded:
        return forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR', '')


# ── Send confirmation email ────────────────────────
def send_donation_confirmation(donation):
    try:
        send_mail(
            subject = '🌱 Thank you for supporting AgriLearn!',
            message = f"""
Dear {donation.donor_name or 'Supporter'},

Thank you for your generous donation of ₦{donation.amount:,.2f} to AgriLearn.

Your support helps us create free farming guides and educational
resources for smallholder farmers across Africa.

Donation Reference: {donation.reference}
Amount: ₦{donation.amount:,.2f}
{'Monthly donation — you will be charged monthly.' if donation.monthly else ''}

With gratitude,
The AgriLearn Team
            """.strip(),
            from_email    = settings.DEFAULT_FROM_EMAIL,
            recipient_list = [donation.email],
            fail_silently  = True,
        )
    except Exception as e:
        logger.error(f'Failed to send confirmation email: {e}')


# ── Send admin notification ────────────────────────
def send_admin_notification(donation):
    try:
        send_mail(
            subject = f'New Donation: ₦{donation.amount:,.2f} from {donation.email}',
            message = f"""
New donation received on FemAgro:

Name:      {donation.donor_name or 'Anonymous'}
Email:     {donation.email}
Amount:    ₦{donation.amount:,.2f}
Monthly:   {'Yes' if donation.monthly else 'No'}
Anonymous: {'Yes' if donation.anonymous else 'No'}
Reference: {donation.reference}
Time:      {donation.created_at}
            """.strip(),
            from_email    = settings.DEFAULT_FROM_EMAIL,
            recipient_list = [settings.EMAIL_HOST_USER],
            fail_silently  = True,
        )
    except Exception as e:
        logger.error(f'Failed to send admin notification: {e}')


# ── Main donation view ─────────────────────────────
def donation_page(request):

    if request.method == 'POST':

        # ── Rate limit check ───────────────────
        ip = get_client_ip(request)
        if is_rate_limited(ip):
            form = DonationForm()
            return render(request, 'donate.html', {
                'form':        form,
                'rate_limited': True,
                'total':       _get_total(),
                'goal':        1000000,
                'percentage':  _get_percentage(),
            })

        form = DonationForm(request.POST)

        if form.is_valid():

            # Check duplicate submission (same email + amount
            # within last 60 seconds)
            email  = form.cleaned_data['email']
            amount = form.cleaned_data['amount']

            recent = Donation.objects.filter(
                email      = email,
                amount     = amount,
                created_at__gte = timezone.now() - timezone.timedelta(seconds=60)
            ).exists()

            if recent:
                form.add_error(
                    None,
                    'It looks like you already submitted this donation. '
                    'Please wait a moment before trying again.'
                )
                return render(request, 'donate.html', {
                    'form':       form,
                    'total':      _get_total(),
                    'goal':       1000000,
                    'percentage': _get_percentage(),
                })

            # Create donation record (pending)
            donation = Donation.objects.create(
                donor_name = form.cleaned_data['donor_name'],
                email      = email,
                amount     = amount,
                anonymous  = form.cleaned_data['anonymous'],
                monthly    = form.cleaned_data['monthly'],
                reference  = str(uuid.uuid4()).replace('-', '')[:20],
            )

            # ── Call Paystack ──────────────────
            headers = {
                'Authorization': f'Bearer {settings.PAYSTACK_SECRET_KEY}',
                'Content-Type':  'application/json',
            }

            data = {
                'email':        donation.email,
                'amount':       int(donation.amount * 100),
                'reference':    donation.reference,
                'callback_url': request.build_absolute_uri(
                    reverse('paystack_callback')
                ),
                'metadata': {
                    'donor_name': donation.donor_name,
                    'monthly':    donation.monthly,
                    'anonymous':  donation.anonymous,
                }
            }

            try:
                response = requests.post(
                    'https://api.paystack.co/transaction/initialize',
                    json    = data,
                    headers = headers,
                    timeout = 15,
                )
                response_data = response.json()

                if response_data.get('status'):
                    return redirect(
                        response_data['data']['authorization_url']
                    )
                else:
                    logger.error(
                        f'Paystack init failed: {response_data}'
                    )
                    form.add_error(
                        None,
                        f"Payment error: {response_data.get('message', 'Please try again.')}"
                    )

            except ConnectionError:
                logger.error('Paystack connection failed — no internet')
                form.add_error(
                    None,
                    'Could not connect to payment provider. '
                    'Please check your internet and try again, '
                    'or donate via bank transfer below.'
                )

            except Timeout:
                logger.error('Paystack request timed out')
                form.add_error(
                    None,
                    'Payment provider timed out. Please try again.'
                )

            except RequestException as e:
                logger.error(f'Paystack request error: {e}')
                form.add_error(None, 'Payment error. Please try again.')

    else:
        form = DonationForm()

    return render(request, 'donate.html', {
        'form':       form,
        'total':      _get_total(),
        'goal':       1000000,
        'percentage': _get_percentage(),
    })

# ── Verify view (optional manual check) ───────────
def verify_payment(request):
    reference = request.GET.get('reference', '').strip()

    if not reference:
        return redirect('donation_failed')

    donation = Donation.objects.filter(
        reference=reference
    ).first()

    if not donation:
        logger.warning(
            f'Verify: donation not found ref={reference}'
        )
        return redirect('donation_failed')

    if not verify_paystack_transaction(reference, donation):
        logger.warning(
            f'Verify: transaction validation failed ref={reference}'
        )
        return render(request, 'donation_failed.html')

    donation, newly_paid = _mark_donation_paid(donation)

    if newly_paid:
        _notify_donation_paid(donation)

    return render(request, 'donation_success.html', {
        'donation': donation
    })


# ── Webhook (Paystack server-to-server backup) ─────


@csrf_exempt
@require_POST
def paystack_webhook(request):

    paystack_signature = request.headers.get(
        'X-Paystack-Signature', ''
    )

    secret = settings.PAYSTACK_SECRET_KEY.encode('utf-8')

    expected_sig = hmac.new(
        secret,
        request.body,
        hashlib.sha512
    ).hexdigest()

    if not hmac.compare_digest(
        expected_sig,
        paystack_signature
    ):
        logger.warning('Webhook: invalid signature')
        return HttpResponse(status=400)

    try:
        payload = json.loads(request.body)

        event = payload.get('event')
        transaction_data = payload.get('data', {})
        reference = transaction_data.get('reference')

        if event != 'charge.success' or not reference:
            return HttpResponse(status=200)

        donation = Donation.objects.filter(
            reference=reference
        ).first()

        if not donation:
            logger.warning(
                f'Webhook: unknown donation ref={reference}'
            )
            return HttpResponse(status=200)

        # Verify directly with Paystack before marking as paid
        if not verify_paystack_transaction(reference, donation):
            logger.warning(
                f'Webhook: transaction verification failed ref={reference}'
            )
            return HttpResponse(status=200)

        donation, newly_paid = _mark_donation_paid(donation)

        if newly_paid:
            _notify_donation_paid(donation)

            logger.info(
                f'Webhook: donation {reference} marked paid'
            )

    except Exception:
        logger.exception('Webhook processing error')

    return HttpResponse(status=200)


# ── Paystack callback (user returns after payment) ─
def paystack_callback(request):
    reference = request.GET.get('reference', '').strip()

    if not reference:
        return redirect('donation_failed')

    donation = Donation.objects.filter(
        reference=reference
    ).first()

    if not donation:
        logger.warning(
            f'Callback: donation not found ref={reference}'
        )
        return redirect('donation_failed')

    if not verify_paystack_transaction(reference, donation):
        logger.warning(
            f'Callback: transaction validation failed ref={reference}'
        )
        return redirect('donation_failed')

    donation, newly_paid = _mark_donation_paid(donation)

    if newly_paid:
        _notify_donation_paid(donation)

    return redirect('donation_success')


def donation_success(request):
    return render(request, 'donation_success.html')

def donation_failed(request):
    return render(request, 'donation_failed.html')

def _get_total():
    return Donation.objects.filter(
        status='paid'
    ).aggregate(Sum('amount'))['amount__sum'] or 0


def _get_percentage():
    total = _get_total()
    goal  = 1000000
    return min((total / goal) * 100, 100)


from decimal import Decimal
import requests

def verify_paystack_transaction(reference, donation):

    if reference != donation.reference:
        return False

    try:
        response = requests.get(
            f'https://api.paystack.co/transaction/verify/{reference}',
            headers={
                'Authorization': f'Bearer {settings.PAYSTACK_SECRET_KEY}'
            },
            timeout=15
        )

        response.raise_for_status()
        result = response.json()

        if not result.get('status'):
            return False

        transaction_data = result.get('data') or {}

        expected_amount = int(donation.amount * 100)

        return (
            transaction_data.get('status') == 'success'
            and transaction_data.get('reference') == donation.reference
            and transaction_data.get('amount') == expected_amount
            and transaction_data.get('currency') == 'NGN'
        )

    except (requests.RequestException, ValueError) as error:
        logger.error(
            f'Paystack verification error: {error}'
        )
        return False

def _mark_donation_paid(donation):

    with transaction.atomic():
        locked_donation = Donation.objects.select_for_update().get(
            pk=donation.pk
        )

        if locked_donation.status == 'paid':
            return locked_donation, False

        locked_donation.status = 'paid'
        locked_donation.save(update_fields=['status'])

    return locked_donation, True


def _notify_donation_paid(donation):

    try:
        send_donation_confirmation(donation)
    except Exception:
        logger.exception(
            f'Could not send donor confirmation: {donation.reference}'
        )

    try:
        send_admin_notification(donation)
    except Exception:
        logger.exception(
            f'Could not send admin notification: {donation.reference}'
        )