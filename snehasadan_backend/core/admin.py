from django.contrib import admin
from .models import Donation


@admin.register(Donation)
class DonationAdmin(admin.ModelAdmin):
    list_display = ('donor_name', 'donor_email', 'amount', 'status', 'receipt_no', 'invoice_no', 'created_at')
    list_filter = ('status',)
    search_fields = ('donor_name', 'donor_email', 'razorpay_payment_id', 'receipt_no', 'invoice_no')
