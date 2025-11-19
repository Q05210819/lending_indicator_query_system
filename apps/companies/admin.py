from django.contrib import admin
from .models import Company, CaseInfo, RiskIndicator, CompanyRatingBasis

admin.site.register(Company)
admin.site.register(CaseInfo)
admin.site.register(RiskIndicator)
admin.site.register(CompanyRatingBasis)
