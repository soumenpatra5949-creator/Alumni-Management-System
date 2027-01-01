from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # accounts.urls owns '/' (home), '/register/', '/send-otp/'
    path('', include('accounts.urls')),

    path('admin/', admin.site.urls),

    # allauth must come BEFORE accounts.urls' /accounts/ prefix
    # if accounts.urls is mounted at root, allauth's /accounts/login/ etc.
    # still work because they use the 'accounts/' prefix internally.
    path('accounts/', include('allauth.urls')),

    path('profile/', include('profiles.urls')),
    path('directory/', include('directory.urls')),
    path('reports/', include('reports.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
