from django.urls import include, path
from . import views
path('chatbot/', views.chatbot_view, name='chatbot'),
urlpatterns = [


    path('chatbot/', views.chatbot_view, name='chatbot'),
path('chatbot/history/', views.chat_history_list, name='chat_history_list'),
path('chatbot/session/<uuid:session_id>/', views.chat_session_messages, name='chat_session_messages'),


    #donate
     path('donate/', views.donate, name='donate'),
    path('donate/pay/', views.donation_page, name='donation_page'),


    #login
    


    #home
    path('', views.home, name='home'),

    #about us 
    path('about-snehasadan/', views.about_snehasadan, name='about_snehasadan'),

    path('vision-mission/', views.vision_mission, name='vision_mission'),

    path('goals-objectives/', views.goals_objectives, name='goals_objectives'),

    path('annual-report/', views.annual_report, name='annual_report'),


    # policy 
    path('human-policy/', views.human_policy, name='human_policy'),

    path('gender-policy/', views.gender_policy, name='gender_policy'),

    path('procurement-policy/', views.procurement_financial_policy, name='procurement_financial_policy'),

    #admin
    path('directory/', views.directory, name='directory'),

    path('recruitment/', views.recruitment, name='recruitment'),

    path('notice-board/', views.notice_board, name='notice_board'),

    #procurment
    path('tenders/', views.tenders, name='tenders'),

    path('invitation-quotation/', views.invitation_quotation, name='invitation_quotation'),


    #media
    path('photo-gallery/', views.photo_gallery, name='photo_gallery'),

    path('video-gallery/', views.video_gallery, name='video_gallery'),

    path('events/', views.event, name='event'),


    #Area of Works
    path('hiv-aids-prevention/', views.hiv_aids_prevention, name='hiv_aids_prevention'),

    path('counselling-screening/', views.counselling_screening, name='counselling_screening'),

    path('care-support-service/', views.care_support_service, name='care_support_service'),

    path('awareness-education/', views.awareness_education, name='awareness_education'),

    path('womens-child-welfare/', views.womens_child_welfare, name='womens_child_welfare'),

    path('youth-development/', views.youth_development, name='youth_development'),

    path('community-outreach/', views.community_outreach, name='community_outreach'),

    path('skill-development/', views.skill_development, name='skill_development'),

    path('health-camps/', views.health_camps, name='health_camps'),


    #core Activity
    path('health/', views.health, name='health'),

    path('education/', views.education, name='education'),

    path('culture/', views.culture, name='culture'),

    path('environment/', views.environment, name='environment'),

    path('social/', views.social, name='social'),

    path('sport/', views.sport, name='sport'),


    #contact us
    path('contact/', views.contact, name='contact'),


    #latesst Updates
    path('news/', views.news, name='news'),
    path('search/', views.site_search, name='site_search'),

    path('chatbot/delete/<uuid:session_id>/', views.delete_chat_session, name='delete_chat_session'),
path('chatbot/delete-all/', views.delete_all_chats, name='delete_all_chats'),

    # File download/view endpoints
    path('download/<str:file_type>/<int:file_id>/', views.download_file, name='download_file'),
    path('view/<str:file_type>/<int:file_id>/', views.view_file, name='view_file'),

]