
from django.urls import path

from . import views


urlpatterns = [
    path('', views.home, name='home'),
    # path("crops/", views.crop_list, name="crop_list"),
    path("crop/<int:id>/", views.crop_detail, name="crop_detail"),
    path('about/', views.AboutView.as_view(), name='about'),
    path('services/', views.ServicesView.as_view(), name='services'),

    path('livestock/', views.livestock_list, name='livestock_list'),
    path('livestock/<int:id>/', views.livestock_detail, name='livestock_detail'),

    # path('products/', views.ProductsView.as_view(), name='products'),
    path('blog/', views.blog_list, name='blog'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('contact/', views.ContactView.as_view(), name='contact'),
    path('search/',views.search,name='search'),
    path('guides/',views.guides,name='guides'),
    path('guides/<slug:slug>/',views.guide_detail,name='guide_detail'),
    path('farm-technology/',views.farm_technology,name='farm_technology'),
    path('farm-technology/<slug:slug>/',views.technology_detail,name='technology_detail'),

    # Category listing — slug matches the href values in navbar

    path('category/<slug:slug>/', views.category_list, name='category_list'),
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.logout_view, name='logout'),
    path('donate/',views.donation_page,name='donate'),
    path('donation/verify/',views.verify_payment,name='verify_payment'),
    path('paystack/webhook/',views.paystack_webhook,
    name='paystack_webhook'),
    path('paystack/callback/',views.paystack_callback,
    name='paystack_callback'),
    # donation success and failed urls
    path('donate/success/',views.donation_success,    name='donation_success'),
    path('donate/failed/',views.donation_failed,     name='donation_failed'),
    # seller and makerketplace related urls
    path('marketplace/seller/register/',views.seller_register,
    name='seller_register'),
    path('marketplace/seller/dashboard/',views.seller_dashboard,
    name='seller_dashboard'),
    path(
    'marketplace/seller/enquiries/export/',
    views.export_seller_enquiries,
    name='export_seller_enquiries'),
    path('marketplace/seller/listings/create/',
    views.create_marketplace_listing,
    name='create_marketplace_listing'),
    path('marketplace/admin-dashboard/',views.custom_admin_dashboard,name='custom_admin_dashboard'),
    path('marketplace/',views.marketplace_home,
    name='marketplace_home'),

    path('marketplace/admin-management/',views.marketplace_admin_management,
        name='marketplace_admin_management'),


    path(
        'marketplace/admin-management/seller/<int:seller_id>/approve/',
        views.approve_seller,
        name='approve_seller'
    ),
    path(
        'marketplace/admin-management/seller/<int:seller_id>/reject/',
        views.reject_seller,
    name='reject_seller'),
    path('marketplace/admin-management/listing/<int:listing_id>/approve/',views.approve_listing,name='approve_listing'),
    path('marketplace/admin-management/listing/<int:listing_id>/reject/', views.reject_listing, name='reject_listing'
    ),
    path(
        'marketplace/admin-management/listing/<int:listing_id>/deactivate/',
        views.deactivate_listing,
        name='deactivate_listing'
    ),

    path(
        'marketplace/admin-management/listing/<int:listing_id>/reactivate/',
        views.reactivate_listing,
        name='reactivate_listing'
    ),
    path('marketplace/product/<int:listing_id>/',
    views.marketplace_product_detail,
    name='marketplace_product_detail'),
    path('marketplace/seller/enquiries/<int:enquiry_id>/status/',
    views.update_enquiry_status,
    name='update_enquiry_status'),

    path('marketplace/seller/listings/<int:listing_id>/edit/',
    views.edit_marketplace_listing,
    name='edit_marketplace_listing'),

    path(
        'marketplace/seller/listings/<int:listing_id>/status/',
        views.update_seller_listing_status,
        name='update_seller_listing_status'
    ),


]