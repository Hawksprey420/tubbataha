from django.contrib import admin
from .models import (AccountGroup, AccountClassification, AccountCategory, ChartOfAccount,
                     FeeTemplate, FeeTemplateEntry, Assessment, AssessmentLineItem,
                     PromissoryNote, DebitCreditMemo, StudentLedger, StudentClearance,
                     ExaminationPermit, ScholarGrant, SubjectSpecialFee)

@admin.register(ChartOfAccount)
class ChartOfAccountAdmin(admin.ModelAdmin):
    list_display = ['account_code', 'account_name', 'account_type', 'fund_group']
    list_filter = ['account_type']
    search_fields = ['account_code', 'account_name']

class FeeTemplateEntryInline(admin.TabularInline):
    model = FeeTemplateEntry
    extra = 0

@admin.register(FeeTemplate)
class FeeTemplateAdmin(admin.ModelAdmin):
    list_display = ['template_code', 'academic_program', 'year_level', 'academic_year_term', 'is_flat_rate']
    list_filter = ['academic_program', 'is_flat_rate']
    inlines = [FeeTemplateEntryInline]

class AssessmentLineItemInline(admin.TabularInline):
    model = AssessmentLineItem
    extra = 0

@admin.register(Assessment)
class AssessmentAdmin(admin.ModelAdmin):
    list_display = ['student', 'academic_year_term', 'total_amount', 'is_finalized']
    list_filter = ['is_finalized', 'academic_year_term']
    inlines = [AssessmentLineItemInline]

admin.site.register(AccountGroup)
admin.site.register(AccountClassification)
admin.site.register(AccountCategory)
admin.site.register(SubjectSpecialFee)
admin.site.register(PromissoryNote)
admin.site.register(DebitCreditMemo)
admin.site.register(StudentLedger)
admin.site.register(StudentClearance)
admin.site.register(ExaminationPermit)
admin.site.register(ScholarGrant)
