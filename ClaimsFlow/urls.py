from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from organization.views import OrganizationViewSet
from practice.views import PracticeViewSet
from patient.views import PatientViewSet
from claim.views import ClaimViewSet
from procedure.views import ProcedureViewSet
from payment.views import PaymentViewSet
from users.views import CustomUserViewSet
from report import urls
from rest_framework.authtoken.views import obtain_auth_token


router = DefaultRouter()
router.register("organization", OrganizationViewSet, basename="organization")
router.register('users', CustomUserViewSet, basename='user')
router.register("practice", PracticeViewSet, basename="practice")
router.register("patient", PatientViewSet, basename="patient")
router.register("claim", ClaimViewSet, basename="claim")
router.register("procedure", ProcedureViewSet, basename="procedure")
router.register("payment", PaymentViewSet, basename="payment")

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/", include(router.urls)),
    path("api/report/", include("report.urls")),
    path('api/auth/token/', obtain_auth_token, name='api-token-auth'),
    path('api/auth/', include('rest_framework.urls')),
]
