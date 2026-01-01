
from django.contrib import admin
from django.urls import path
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from users.views import EmailLoginView, PhoneLoginView, SetupPinView, UserCreateView,  UserProfileView, VerifyPinView
from transactions.views import PackageViewSet, TransactionViewSet


router = DefaultRouter()
router.register(r'packages', PackageViewSet, basename='package')
router.register(r'transactions', TransactionViewSet, basename='transaction') 
urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/register/', UserCreateView.as_view(), name='register'),
    path('api/auth/login/phone/', PhoneLoginView.as_view(), name='phone-login'),
    path('api/auth/login/email/', EmailLoginView.as_view(), name='email-login'),
    path('api/auth/login/setup-pin/', SetupPinView.as_view(), name='setup-pin'),
    path('api/auth/login/verify-pin/', VerifyPinView.as_view(), name='setup-pin'),
    path('api/auth/profile/', UserProfileView.as_view(), name='profile'),
    path('api/', include(router.urls)),
]
