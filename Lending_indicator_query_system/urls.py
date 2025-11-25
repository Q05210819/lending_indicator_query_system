from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import UserViewSet
from apps.companies.views import CompanyViewSet, CaseInfoViewSet, CompanyRatingBasisViewSet
from apps.risk_assessment.views import RiskAssessmentViewSet
from apps.permissions.views import MenuViewSet, UserGroupViewSet
from apps.ai_analysis.views import AIAnalysisViewSet

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'companies', CompanyViewSet, basename='company')
router.register(r'company-rating-basis', CompanyRatingBasisViewSet, basename='company-rating-basis')
router.register(r'cases', CaseInfoViewSet, basename='case')
router.register(r'risk-assessments', RiskAssessmentViewSet, basename='risk-assessment')
router.register(r'menus', MenuViewSet, basename='menu')
router.register(r'user-groups', UserGroupViewSet, basename='user-group')
router.register(r'ai-analysis', AIAnalysisViewSet, basename='ai-analysis')

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/token/refresh/", TokenRefreshView.as_view(), name='token_refresh'),
]
