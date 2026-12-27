import uuid
from email.mime.image import MIMEImage
from datetime import datetime
from pathlib import Path

import razorpay
from django.conf import settings
from django.core.mail import EmailMessage
from django.shortcuts import render, get_object_or_404
from django.template.loader import render_to_string
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Donation

client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))


@api_view(['POST'])
def create_order(request):
    """
    Step 1: Frontend calls this AFTER user fills the Name/Email/Amount popup.
    Creates a Razorpay order and a matching Donation record (status=created).
    """
    try:
        amount_rupees = float(request.data['amount'])
        amount_paise = int(amount_rupees * 100)

        order = client.order.create({
            "amount": amount_paise,
            "currency": "INR",
            "payment_capture": 1
        })

        Donation.objects.create(
            donor_name=request.data.get('donor_name', ''),
            donor_email=request.data.get('donor_email', ''),
            amount=amount_rupees,
            razorpay_order_id=order['id'],
            status='created'
        )

        return Response(order)
    except Exception as e:
        return Response({"error": str(e)}, status=400)


@api_view(['POST'])
def verify_payment(request):
    """
    Step 2: Frontend calls this after the Razorpay checkout popup succeeds
    (user has already chosen Card / UPI / NetBanking / Wallet on Razorpay's
    own screen — that part is automatic, no extra code needed for it).

    This verifies the payment is genuine, saves final details, and emails
    the donor a link to their receipt page.
    """
    params = {
        'razorpay_order_id': request.data.get('razorpay_order_id'),
        'razorpay_payment_id': request.data.get('razorpay_payment_id'),
        'razorpay_signature': request.data.get('razorpay_signature'),
    }

    try:
        client.utility.verify_payment_signature(params)
    except Exception:
        Donation.objects.filter(
            razorpay_order_id=params['razorpay_order_id']
        ).update(status='failed')
        return Response({"status": "failed", "message": "Signature verification failed"}, status=400)

    try:
        donation = Donation.objects.get(razorpay_order_id=params['razorpay_order_id'])
    except Donation.DoesNotExist:
        return Response({"status": "failed", "message": "Order not found"}, status=404)

    # Fetch full payment details from Razorpay (to get bank reference / method used)
    payment = client.payment.fetch(params['razorpay_payment_id'])
    bank_ref = (
        payment.get('acquirer_data', {}).get('bank_transaction_id')
        or payment.get('acquirer_data', {}).get('rrn')
        or params['razorpay_payment_id']
    )

    receipt_no = "SF" + str(uuid.uuid4().int)[:10]
    invoice_no = "INV" + datetime.now().strftime("%Y%m%d") + str(uuid.uuid4().int)[:6]

    donation.razorpay_payment_id = params['razorpay_payment_id']
    donation.receipt_no = receipt_no
    donation.invoice_no = invoice_no
    donation.bank_reference_no = bank_ref
    donation.status = 'success'
    donation.donor_name = request.data.get('donor_name', donation.donor_name)
    donation.donor_email = request.data.get('donor_email', donation.donor_email)
    donation.save()

    receipt_url = f"{settings.SITE_URL}/receipt/{receipt_no}/"

    # ---- Send email with a link to the receipt page ----
    # NOTE: Email apps (Gmail app, Outlook, etc.) block JavaScript, so an
    # actual working "Save as PDF" / "Print" button cannot run inside the
    # email itself. Instead, the email shows a styled preview + a button
    # that opens the real receipt webpage — THAT page has the working
    # Print / Save as PDF buttons.
    if donation.donor_email:
        context = {
            "receipt_no": receipt_no,
            "invoice_no": invoice_no,
            "payment_id": params['razorpay_payment_id'],
            "bank_reference_no": bank_ref,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "amount": donation.amount,
            "donor_name": donation.donor_name or "Donor",
            "order_id": params['razorpay_order_id'],
            "receipt_url": receipt_url,
            "foundation_name": settings.FOUNDATION_NAME,
            "account_no": settings.FOUNDATION_ACCOUNT_NO,
            "reg_12a": settings.FOUNDATION_12A_NO,
            "reg_80g": settings.FOUNDATION_80G_NO,
        }
        html_content = render_to_string("receipt_email.html", context)

        email = EmailMessage(
            subject=f"Payment Receipt - {settings.FOUNDATION_NAME}",
            body=html_content,
            to=[donation.donor_email],
        )
        email.content_subtype = "html"
        logo_path = Path(settings.BASE_DIR).parent / "apps" / "NGOapp" / "static" / "images" / "Snehsadan Logo.jpg"
        if logo_path.is_file():
            logo = MIMEImage(logo_path.read_bytes(), _subtype="jpeg")
            logo.add_header("Content-ID", "<snehasadan-logo>")
            logo.add_header("Content-Disposition", "inline", filename="snehasadan-logo.jpg")
            email.attach(logo)
        try:
            email.send()
        except Exception as e:
            # Payment already succeeded — don't fail the request just because email failed.
            print("Email sending failed:", e)

    return Response({"status": "success", "receipt_no": receipt_no, "receipt_url": receipt_url})


def receipt_view(request, receipt_no):
    """
    The actual receipt WEBPAGE (not email) — this is what the email's button
    links to. Has real, working Print and Save-as-PDF buttons (via browser's
    print dialog), and is responsive on mobile/laptop/desktop.
    """
    donation = get_object_or_404(Donation, receipt_no=receipt_no, status='success')

    context = {
        "receipt_no": donation.receipt_no,
        "invoice_no": donation.invoice_no,
        "payment_id": donation.razorpay_payment_id,
        "bank_reference_no": donation.bank_reference_no,
        "date": donation.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        "amount": donation.amount,
        "donor_name": donation.donor_name or "Donor",
        "logo_url": settings.FOUNDATION_LOGO_URL,
        "foundation_name": settings.FOUNDATION_NAME,
        "account_no": settings.FOUNDATION_ACCOUNT_NO,
        "reg_12a": settings.FOUNDATION_12A_NO,
        "reg_80g": settings.FOUNDATION_80G_NO,
    }
    return render(request, "receipt_page.html", context)
