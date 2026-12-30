from django.urls import path
from . import admin_views, views

urlpatterns = [
    path("", views.home, name="home"),
    path("healthz/", views.healthz, name="healthz"),
    path("media-asset/<int:pk>/", views.media_asset_view, name="media_asset"),
    path("blog/", views.blog_list, name="blog_list"),
    path("blog-image/<int:pk>/", views.blog_image_view, name="blog_image"),
    path("blog/<slug:slug>/", views.blog_detail, name="blog_detail"),
    path("about/", views.about, name="about"),
    path("services/", views.services, name="services"),
    path("services/<slug:slug>/", views.service_detail, name="service_detail"),
    path("industries/", views.industries, name="industries"),
    path("portfolio/", views.portfolio, name="portfolio"),
    path("clients/", views.clients, name="clients"),
    path("process/", views.process, name="process"),
    path("contact/", views.contact, name="contact"),
    path("careers/", views.careers, name="careers"),
    path("terms/", views.terms, name="terms"),
    path("privacy/", views.privacy, name="privacy"),
    path("refund-policy/", views.refund_policy, name="refund_policy"),
    path("api/chatbot/", views.chatbot_api, name="chatbot_api"),
    path("api/enquiry/", views.enquiry_api, name="enquiry_api"),
    # Custom Viswik Admin Panel
    path("admin/", admin_views.admin_dashboard, name="viswik_admin"),
    path("admin/login/", admin_views.admin_login, name="viswik_admin_login"),
    path("admin/logout/", admin_views.admin_logout, name="viswik_admin_logout"),
    path("admin/delete/<str:model_name>/<int:pk>/", admin_views.admin_delete_item, name="viswik_admin_delete"),
    path("admin/bulk-delete/<str:model_name>/", admin_views.admin_bulk_delete, name="viswik_admin_bulk_delete"),
    path("admin/inquiry/<int:pk>/toggle/", admin_views.admin_toggle_inquiry, name="viswik_admin_toggle_inquiry"),
    path("admin/career/<int:pk>/resume/", admin_views.admin_download_resume, name="viswik_admin_resume"),
]
