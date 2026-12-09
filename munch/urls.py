"""
Digtizaing Munch Art URL Configuration

The `urlpatterns` list routes URLs to views.
"""

from django.contrib import admin
from django.urls import path, include
from django.conf.urls.i18n import i18n_patterns
from django.utils.translation import gettext_lazy as _
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf.urls.static import static
from django.conf import settings
from rest_framework import routers

from munch.abstract import auth_views

# Configure admin site
admin.site.index_title = _('admin.site.index_title')
admin.site.site_header = _('admin.site.site_header')
admin.site.site_title = _('admin.site.site_title')

# Create main router
router = routers.DefaultRouter()

# Basic URL patterns
urlpatterns = [
    path("i18n/", include("django.conf.urls.i18n")),
    # Session authentication for the frontend
    path("api/auth/csrf/", auth_views.CsrfView.as_view(), name="auth-csrf"),
    path("api/auth/login/", auth_views.LoginView.as_view(), name="auth-login"),
    path("api/auth/logout/", auth_views.LogoutView.as_view(), name="auth-logout"),
    path("api/auth/me/", auth_views.MeView.as_view(), name="auth-me"),
]

# Include app URLs if they exist
apps = []
for app in getattr(settings, 'APPS_LOCAL', []):
    try:
        apps.append(path('', include(f"apps.{app['name']}.urls")))
    except ImportError:
        # App doesn't have URLs defined yet
        pass

# Add i18n patterns
urlpatterns += i18n_patterns(
    path('', include(router.urls)),
    path('admin/', admin.site.urls),
    *apps,
    prefix_default_language=False
)

# Static and media files
urlpatterns += staticfiles_urlpatterns()
urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

if getattr(settings, "ENABLE_DEBUG_TOOLBAR", False):
    from debug_toolbar.toolbar import debug_toolbar_urls
    urlpatterns += debug_toolbar_urls()
