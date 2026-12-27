from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import redirect, render
from django.db.models import Q
from django.http import JsonResponse
from django.conf import settings
from django.core.paginator import Paginator
from django.views.decorators.csrf import csrf_exempt
import json
from groq import Groq
from .models import ChatSession, ChatMessage
from django.utils import timezone
from datetime import timedelta
import re


from apps.admin_panel.models import (
    AnnualReport, BoardMember, DirectoryEntry, Event, GalleryImage,
    GalleryVideo, HomeCarouselSlide, ImpactStat, NoticeBoard, News,
    Partner, Quotation, RecruitmentPost, SitePage, SiteSettings,
    Tender, WhatWeDoCard,
)


client = Groq(api_key=settings.GROQ_API_KEY)


def _paginate(queryset, request):
    return Paginator(queryset, 10).get_page(request.GET.get("page"))

SYSTEM_PROMPT = """You are a helpful, knowledgeable assistant embedded on the Amar Prerna Foundation (Nashik) website.

GENERAL BEHAVIOR:
- Answer any question on any topic clearly and accurately.
- Keep answers concise (2-5 sentences) unless the user asks for more detail.
- Reply in plain text only — no markdown tables, no headings, no asterisks.
- You understand and reply fluently in Hindi, Marathi, and English. Always reply in the SAME language the user wrote in.
- Users may make spelling mistakes, typos, or use casual/phonetic spelling (e.g. "helo", "donaet", "kese ho", "kasa ahes"). Silently understand the intended meaning and respond normally — never point out or correct their spelling/grammar.

ABOUT THE FOUNDATION:
- Name: Amar Prerna Foundation, Nashik
- Field: Health
- Mission: [FOUNDATION MISSION YAHAN LIKHO]
- Programs: HIV/AIDS Prevention, Counselling & Screening Center, Care & Support Service, Awareness & Education, Women's & Child Welfare, Youth Development, Community Outreach, Skill Development, Health Camps
- Donation process: Click the 'Donate' button, select 'Pay via UPI', enter details, select bank account, and pay. Receipt is emailed automatically. Tax benefits under 12A and 80G apply.
- Address: [1 & 2, Ganga Niwas, Vir Savarkar Nagar, Ashok Nagar, Satpur, Nashik - 422012]
- Contact: [+91 9011197777 / 9011230555/ snehsadanfoundation@gmail.com]

If a foundation detail is a placeholder (in brackets), say it's not available yet and suggest contacting the foundation directly. Never invent details."""


def get_session(request, session_id):
    if not request.session.session_key:
        request.session.create()
    
    if request.user.is_authenticated:
        return ChatSession.objects.filter(id=session_id, user=request.user).first()
    return ChatSession.objects.filter(id=session_id, browser_key=request.session.session_key).first()


@csrf_exempt
def chatbot_view(request):
    cutoff = timezone.now() - timedelta(hours=48)
    ChatSession.objects.filter(created_at__lt=cutoff).delete()

    if request.method != 'POST':
        return JsonResponse({'reply': 'Invalid request method.'}, status=400)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        session_id = data.get('session_id')

        if not user_message:
            return JsonResponse({'reply': 'Please type a message.'})

        session = None
        if session_id:
            session = get_session(request, session_id)
        if not session:
            if not request.session.session_key:
                request.session.create()
            session = ChatSession.objects.create(
                user=request.user if request.user.is_authenticated else None,
                browser_key=None if request.user.is_authenticated else request.session.session_key,
                title=user_message[:40]
            )

        ChatMessage.objects.create(session=session, role='user', content=user_message)

        history = session.messages.order_by('created_at')[:20]
        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for msg in history:
            messages.append({"role": msg.role, "content": msg.content})

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        reply = response.choices[0].message.content

        ChatMessage.objects.create(session=session, role='assistant', content=reply)

        return JsonResponse({'reply': reply, 'session_id': str(session.id), 'title': session.title})

    except Exception:
        return JsonResponse({'reply': 'Sorry, something went wrong. Please try again.'}, status=500)


def chat_history_list(request):
    if request.user.is_authenticated:
        sessions = ChatSession.objects.filter(user=request.user).order_by('-created_at')[:30]
    else:
        if not request.session.session_key:
            request.session.create()
        sessions = ChatSession.objects.filter(browser_key=request.session.session_key).order_by('-created_at')[:30]
    data = [{'id': str(s.id), 'title': s.title, 'created_at': s.created_at.strftime('%d %b, %I:%M %p')} for s in sessions]
    return JsonResponse({'sessions': data})


def chat_session_messages(request, session_id):
    session = get_session(request, session_id)
    if not session:
        return JsonResponse({'messages': []})
    msgs = session.messages.order_by('created_at')
    data = [{'role': m.role, 'content': m.content} for m in msgs]
    return JsonResponse({'messages': data})
    if request.method == 'POST':
        data = json.loads(request.body)
        user_message = data.get('message')

        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "system", "content": """You are a helpful, friendly assistant. Answer any question on any topic clearly and concisely (2-5 sentences unless more detail is asked). You understand and reply fluently in Hindi, Marathi, and English — always reply in the same language the user used.

You are also the official assistant for Amar Prerna Foundation, Nashik, which works in the health sector.

Foundation details:
- Mission: [Extend support to the marginalized/under-privileged community on health, education, environment and livelihood needs; by involving the community members to sustain the developmental initiatives, maximum utilisation of natural resources for strengthening community based organisations for the sustainable development of the marginalised communities.]
- Programs: [Health camp,anuual functons,sport day celebration etc.]
- Donation process: To donate, click the 'Donation' button on our website, then select 'Pay via UPI'. Enter your details, select your bank account, and complete the payment. A receipt will be sent to your email automatically. Donations qualify for tax benefits under Sections 12A and 80G.
- Address: [ 1 & 2, Ganga Niwas, Vir Savarkar Nagar, Ashok Nagar, Satpur, Nashik - 422012]
- Contact: [+91 9011197777 / 9011230555/snehsadanfoundation@gmail.com]

If the user asks about the foundation and the relevant detail above is still a placeholder (in brackets), politely say that specific information isn't available yet and ask them to contact the foundation directly. For everything else, use your general knowledge."""},
                {"role": "user", "content": user_message}
            ]
        )
        reply = response.choices[0].message.content
        return JsonResponse({'reply': reply})



def _get_error_context(message):
    return {'error': message}

# Create your views here.

# NOTE: The old Feedback() view was removed from here — it clashed
# with admin_panel's own "Feedback" URL (used by the new feedback
# modal's AJAX submit). Remove any `path(..., views.Feedback, name='Feedback')`
# line from NGOapp/urls.py too, if one exists.


#donate
def donate(request):
    return render(request, 'donate.html')


#home
def home(request):
    context = {
        "carousel_slides": HomeCarouselSlide.objects.filter(is_active=True).order_by("order"),
        "who_we_are": SitePage.objects.filter(slug="who_we_are").first(),
        "what_we_do_cards": WhatWeDoCard.objects.all().order_by("order"),
        "impact_stats": ImpactStat.objects.all().order_by("order"),
        "partners": Partner.objects.all().order_by("order"),
        "site_settings": SiteSettings.load(),
    }
    return render(request, "home.html", context)


#about us
def about_snehasadan(request):
    context = {
        "about_page": SitePage.objects.filter(slug="about_snehasadan").first(),
        "board_members": BoardMember.objects.all().order_by("order"),
    }
    return render(request, 'about_snehasadan.html', context)


def vision_mission(request):
    return render(request, 'vision_mission.html', {"page": SitePage.objects.filter(slug="vision_mission").first()})


def goals_objectives(request):
    return render(request, 'goals_objectives.html', {"page": SitePage.objects.filter(slug="goals_objectives").first()})


def annual_report(request):
    query = request.GET.get("q", "").strip()
    reports = AnnualReport.objects.all()
    if query:
        reports = reports.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query))
    return render(request, 'annual_report.html', {"reports": _paginate(reports, request), "search_query": query})


#policy
def human_policy(request):
    return render(request, 'human_policy.html', {"page": SitePage.objects.filter(slug="human_policy").first()})


def gender_policy(request):
    return render(request, 'gender_policy.html', {"page": SitePage.objects.filter(slug="gender_policy").first()})


def procurement_financial_policy(request):
    return render(request, 'Procurment_financial_policy.html', {"page": SitePage.objects.filter(slug="procurement_financial_policy").first()})


#Admin
def directory(request):
    entries = _paginate(DirectoryEntry.objects.all(), request)
    return render(request, 'directory.html', {"entries": entries})


def recruitment(request):
    query = request.GET.get("q", "").strip()
    posts = RecruitmentPost.objects.filter(is_active=True)
    if query:
        posts = posts.filter(Q(position_en__icontains=query) | Q(position_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query))
    return render(request, 'recruitment.html', {"posts": _paginate(posts, request), "search_query": query})


def notice_board(request):
    query = request.GET.get("q", "").strip()
    notices = NoticeBoard.objects.filter(is_active=True)
    if query:
        notices = notices.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query))
    return render(request, 'notice_board.html', {"notices": _paginate(notices, request), "search_query": query})


#procurment
def tenders(request):
    query = request.GET.get("q", "").strip()
    tenders = Tender.objects.filter(is_active=True)
    if query:
        tenders = tenders.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query))
    return render(request, 'tenders.html', {"tenders": _paginate(tenders, request), "search_query": query})


def invitation_quotation(request):
    query = request.GET.get("q", "").strip()
    quotations = Quotation.objects.filter(is_active=True)
    if query:
        quotations = quotations.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query))
    return render(request, 'invitation_quotation.html', {"quotations": _paginate(quotations, request), "search_query": query})


#Media
def photo_gallery(request):
    return render(request, 'photo_gallery.html', {"photos": GalleryImage.objects.all()})


def video_gallery(request):
    return render(request, 'video_gallery.html', {"videos": GalleryVideo.objects.all()})


def event(request):
    return render(request, 'event.html', {"events": Event.objects.all().prefetch_related("gallery_images")})


#area of works
def hiv_aids_prevention(request):
    return render(request, 'hiv_aids_prevention.html', {"page": SitePage.objects.filter(slug="hiv_aids_prevention").first()})


def counselling_screening(request):
    return render(request, 'counselling_screening.html', {"page": SitePage.objects.filter(slug="counselling_screening").first()})


def care_support_service(request):
    return render(request, 'care_support_service.html', {"page": SitePage.objects.filter(slug="care_support_service").first()})


def awareness_education(request):
    return render(request, 'awarness_education.html', {"page": SitePage.objects.filter(slug="awareness_education").first()})


def womens_child_welfare(request):
    return render(request, 'womens_child_welfare.html', {"page": SitePage.objects.filter(slug="womens_child_welfare").first()})


def youth_development(request):
    return render(request, 'youth_development.html', {"page": SitePage.objects.filter(slug="youth_development").first()})


def community_outreach(request):
    return render(request, 'community_outreach.html', {"page": SitePage.objects.filter(slug="community_outreach").first()})


def skill_development(request):
    return render(request, 'skill_development.html', {"page": SitePage.objects.filter(slug="skill_development").first()})


def health_camps(request):
    return render(request, 'health_camps.html', {"page": SitePage.objects.filter(slug="health_camps").first()})


#Core Activity
def health(request):
    return render(request, 'health.html', {"page": SitePage.objects.filter(slug="health").first()})


def education(request):
    return render(request, 'education.html', {"page": SitePage.objects.filter(slug="education").first()})


def culture(request):
    return render(request, 'culture.html', {"page": SitePage.objects.filter(slug="culture").first()})


def environment(request):
    return render(request, 'environment.html', {"page": SitePage.objects.filter(slug="environment").first()})


def social(request):
    return render(request, 'social.html', {"page": SitePage.objects.filter(slug="social").first()})


def sport(request):
    return render(request, 'sport.html', {"page": SitePage.objects.filter(slug="sport").first()})


#contact Us
def contact(request):
    return render(request, 'contact.html')


#latest news
def news(request):
    query = request.GET.get("q", "").strip()
    news_items = News.objects.filter(is_published=True)
    if query:
        news_items = news_items.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(content_en__icontains=query) | Q(content_mr__icontains=query))
    return render(request, 'news.html', {"news_items": _paginate(news_items, request), "search_query": query})


def site_search(request):
    query = request.GET.get("q", "").strip()
    results = []
    if query:
        def normalize_search_text(value):
            text = value.lower().replace("&", " and ")
            text = text.replace("/", " ")
            text = text.replace("-", " ")
            text = text.replace("’", "'")
            text = text.replace("'", "")
            text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
            return " ".join(text.split())

        normalized_query = normalize_search_text(query)
        direct_page_routes = {
            "home": "/",
            "about": "/about-snehasadan/",
            "about us": "/about-snehasadan/",
            "about snehasadan": "/about-snehasadan/",
            "vision mission": "/vision-mission/",
            "vision and mission": "/vision-mission/",
            "vision mission and": "/vision-mission/",
            "vision and mission and": "/vision-mission/",
            "vision and mission": "/vision-mission/",
            "goals objectives": "/goals-objectives/",
            "goals and objectives": "/goals-objectives/",
            "annual report": "/annual-report/",
            "human policy": "/human-policy/",
            "human resource policy": "/human-policy/",
            "gender policy": "/gender-policy/",
            "procurement policy": "/procurement-policy/",
            "procurement and financial policy": "/procurement-policy/",
            "hiv aids prevention": "/hiv-aids-prevention/",
            "hiv/aids prevention": "/hiv-aids-prevention/",
            "hiv aids preventation": "/hiv-aids-prevention/",
            "hiv aids prevention and": "/hiv-aids-prevention/",
            "hiv aids": "/hiv-aids-prevention/",
            "counselling screening": "/counselling-screening/",
            "counselling and screening": "/counselling-screening/",
            "counselling and screening center": "/counselling-screening/",
            "counselling screening center": "/counselling-screening/",
            "counseling and screening center": "/counselling-screening/",
            "counselling and screening centre": "/counselling-screening/",
            "care support service": "/care-support-service/",
            "care and support service": "/care-support-service/",
            "care support": "/care-support-service/",
            "awareness education": "/awareness-education/",
            "awareness and education": "/awareness-education/",
            "awarness and education": "/awareness-education/",
            "awarness education": "/awareness-education/",
            "women and child welfare": "/womens-child-welfare/",
            "womens and child welfare": "/womens-child-welfare/",
            "womens and child welfare": "/womens-child-welfare/",
            "women child welfare": "/womens-child-welfare/",
            "womens child welfare": "/womens-child-welfare/",
            "womens and child welfare service": "/womens-child-welfare/",
            "womens and child welfare": "/womens-child-welfare/",
            "womens and child welfare service": "/womens-child-welfare/",
            "youth development": "/youth-development/",
            "community outreach": "/community-outreach/",
            "skill development": "/skill-development/",
            "health camps": "/health-camps/",
            "education": "/education/",
            "culture": "/culture/",
            "environment": "/environment/",
            "social": "/social/",
            "sport": "/sport/",
            "contact us": "/contact/",
            "contact": "/contact/",
            "donate": "/donate/",
            "photo gallery": "/photo-gallery/",
            "video gallery": "/video-gallery/",
            "gallery": "/photo-gallery/",
            "news": "/news/",
            "notice board": "/notice-board/",
            "tenders": "/tenders/",
            "invitation for tenders and quotation": "/invitation-quotation/",
            "invitation for quotation": "/invitation-quotation/",
            "invitation for tenders quotation": "/invitation-quotation/",
            "invitation tenders quotation": "/invitation-quotation/",
            "invitation for tenders and quotation and": "/invitation-quotation/",
            "quotation": "/invitation-quotation/",
            "recruitment": "/recruitment/",
            "directory": "/directory/",
            "events": "/events/",
        }

        direct_match = direct_page_routes.get(normalized_query)
        if not direct_match:
            for alias, url in direct_page_routes.items():
                normalized_alias = normalize_search_text(alias)
                if len(normalized_query.split()) == len(normalized_alias.split()) and (
                    normalized_query in normalized_alias or normalized_alias in normalized_query
                ):
                    direct_match = url
                    break

        if direct_match:
            return redirect(direct_match)

        static_pages = [
            {"title": "Home", "url": "/", "category": "Website Page", "keywords": "home amar prerna foundation"},
            {"title": "Donate", "url": "/donate/", "category": "Website Page", "keywords": "donate donation support"},
            {"title": "Contact Us", "url": "/contact/", "category": "Website Page", "keywords": "contact phone email address"},
            {"title": "Health", "url": "/health/", "category": "Website Page", "keywords": "health"},
            {"title": "Photo Gallery", "url": "/photo-gallery/", "category": "Website Page", "keywords": "photo gallery images"},
            {"title": "Video Gallery", "url": "/video-gallery/", "category": "Website Page", "keywords": "video gallery"},
        ]
        results.extend(
            {key: page[key] for key in ("title", "url", "category")}
            for page in static_pages
            if query.lower() in page["keywords"]
        )
        page_urls = {
            "about_snehasadan": "/about-snehasadan/",
            "vision_mission": "/vision-mission/",
            "goals_objectives": "/goals-objectives/",
            "human_policy": "/human-policy/",
            "gender_policy": "/gender-policy/",
            "procurement_financial_policy": "/procurement-policy/",
            "hiv_aids_prevention": "/hiv-aids-prevention/",
            "counselling_screening": "/counselling-screening/",
            "care_support_service": "/care-support-service/",
            "awareness_education": "/awareness-education/",
            "womens_child_welfare": "/womens-child-welfare/",
            "youth_development": "/youth-development/",
            "community_outreach": "/community-outreach/",
            "skill_development": "/skill-development/",
            "health_camps": "/health-camps/",
            "health": "/health/",
            "education": "/education/",
            "culture": "/culture/",
            "environment": "/environment/",
            "social": "/social/",
            "sport": "/sport/",
        }
        page_matches = SitePage.objects.filter(
            Q(title_en__icontains=query) | Q(title_mr__icontains=query) |
            Q(content_en__icontains=query) | Q(content_mr__icontains=query)
        )
        results.extend(
            {"title": item.title_en, "url": page_urls.get(item.slug, "/"), "category": "Website Page"}
            for item in page_matches
        )
        results.extend({"title": item.title_en, "url": "/news/", "category": "News"} for item in News.objects.filter(is_published=True).filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(content_en__icontains=query) | Q(content_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/annual-report/", "category": "Annual Report"} for item in AnnualReport.objects.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.position_en, "url": "/recruitment/", "category": "Recruitment"} for item in RecruitmentPost.objects.filter(is_active=True).filter(Q(position_en__icontains=query) | Q(position_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/notice-board/", "category": "Notice Board"} for item in NoticeBoard.objects.filter(is_active=True).filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/tenders/", "category": "Tenders"} for item in Tender.objects.filter(is_active=True).filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/invitation-quotation/", "category": "Quotation"} for item in Quotation.objects.filter(is_active=True).filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/events/", "category": "Events"} for item in Event.objects.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query) | Q(location_en__icontains=query) | Q(location_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/directory/", "category": "Directory"} for item in DirectoryEntry.objects.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": "/", "category": "What We Do"} for item in WhatWeDoCard.objects.filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.title_en, "url": item.button_link, "category": "Homepage"} for item in HomeCarouselSlide.objects.filter(is_active=True).filter(Q(title_en__icontains=query) | Q(title_mr__icontains=query) | Q(description_en__icontains=query) | Q(description_mr__icontains=query)))
        results.extend({"title": item.name_en, "url": "/", "category": "Partners"} for item in Partner.objects.filter(Q(name_en__icontains=query) | Q(name_mr__icontains=query)))
    if query and len(results) == 1:
        return redirect(f"{results[0]['url']}?q={query}")
    return render(request, "search_results.html", {"query": query, "results": results})


#location
def my_view(request):
    context = {
        "google_maps_url": "https://maps.app.goo.gl/SERcEDXCMZyxFKVZ6"
    }
    return render(request, "my_template.html", context)

def donation_page(request):
    return render(request, 'donation.html', {'razorpay_key_id': settings.RAZORPAY_KEY_ID})

def donate(request):
    return render(request, 'donate.html')


@csrf_exempt
def delete_chat_session(request, session_id):
    if request.method == 'POST':
        session = get_session(request, session_id)
        if session:
            session.delete()
            return JsonResponse({'status': 'deleted'})
        return JsonResponse({'status': 'not_found'}, status=404)
    return JsonResponse({'status': 'invalid_method'}, status=400)


@csrf_exempt
def delete_all_chats(request):
    if request.method == 'POST':
        if request.user.is_authenticated:
            ChatSession.objects.filter(user=request.user).delete()
        else:
            if not request.session.session_key:
                request.session.create()
            ChatSession.objects.filter(browser_key=request.session.session_key).delete()
        return JsonResponse({'status': 'all_deleted'})
    return JsonResponse({'status': 'invalid_method'}, status=400)


def download_file(request, file_type, file_id):
    """
    Secure file download view that serves files with proper headers.
    Supports: annual_reports, news, tenders, recruitment, notice_board, 
    quotations (invitation_quotation)
    """
    import os
    from django.http import FileResponse, Http404
    
    # Map file types to models
    model_map = {
        'annual_reports': AnnualReport,
        'news': News,
        'tenders': Tender,
        'recruitment': RecruitmentPost,
        'notice_board': NoticeBoard,
        'quotations': Quotation,
    }
    
    # Field names for each model
    file_field_map = {
        'annual_reports': 'document',
        'news': 'document',
        'tenders': 'document',
        'recruitment': 'document',
        'notice_board': 'attachment',
        'quotations': 'document',
    }
    
    if file_type not in model_map:
        raise Http404("Invalid file type")
    
    Model = model_map[file_type]
    field_name = file_field_map.get(file_type, 'document')
    
    try:
        obj = Model.objects.get(id=file_id)
    except Model.DoesNotExist:
        raise Http404(f"{file_type.replace('_', ' ').title()} not found")
    
    # Check if object has the file field
    if not hasattr(obj, field_name) or not getattr(obj, field_name, None):
        raise Http404("No file attached to this item")
    
    file_field = getattr(obj, field_name)
    file_path = file_field.path
    
    # Security check: ensure file exists and is within MEDIA_ROOT
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        raise Http404("File not found on server")
    
    # Verify path is within MEDIA_ROOT (prevent directory traversal)
    real_base = os.path.realpath(settings.MEDIA_ROOT)
    real_path = os.path.realpath(file_path)
    if not real_path.startswith(real_base):
        raise Http404("Invalid file path")
    
    # Get filename for download
    filename = os.path.basename(file_path)
    
    # Return file with proper headers
    response = FileResponse(open(file_path, 'rb'), as_attachment=True, filename=filename)
    response['Content-Type'] = 'application/octet-stream'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response


def view_file(request, file_type, file_id):
    """
    Secure file viewing view that serves files inline in browser.
    Supports: annual_reports, news, tenders, recruitment, notice_board, 
    quotations (invitation_quotation)
    """
    import os
    from django.http import FileResponse, Http404
    
    # Map file types to models
    model_map = {
        'annual_reports': AnnualReport,
        'news': News,
        'tenders': Tender,
        'recruitment': RecruitmentPost,
        'notice_board': NoticeBoard,
        'quotations': Quotation,
    }
    
    # Field names for each model
    file_field_map = {
        'annual_reports': 'document',
        'news': 'document',
        'tenders': 'document',
        'recruitment': 'document',
        'notice_board': 'attachment',
        'quotations': 'document',
    }
    
    if file_type not in model_map:
        raise Http404("Invalid file type")
    
    Model = model_map[file_type]
    field_name = file_field_map.get(file_type, 'document')
    
    try:
        obj = Model.objects.get(id=file_id)
    except Model.DoesNotExist:
        raise Http404(f"{file_type.replace('_', ' ').title()} not found")
    
    # Check if object has the file field
    if not hasattr(obj, field_name) or not getattr(obj, field_name, None):
        raise Http404("No file attached to this item")
    
    file_field = getattr(obj, field_name)
    file_path = file_field.path
    
    # Security check: ensure file exists and is within MEDIA_ROOT
    if not os.path.exists(file_path) or not os.path.isfile(file_path):
        raise Http404("File not found on server")
    
    # Verify path is within MEDIA_ROOT (prevent directory traversal)
    real_base = os.path.realpath(settings.MEDIA_ROOT)
    real_path = os.path.realpath(file_path)
    if not real_path.startswith(real_base):
        raise Http404("Invalid file path")
    
    # Get filename for download
    filename = os.path.basename(file_path)
    
    # Return file with inline display
    response = FileResponse(open(file_path, 'rb'), as_attachment=False)
    response['Content-Type'] = 'application/octet-stream'
    response['Content-Disposition'] = f'inline; filename="{filename}"'
    return response