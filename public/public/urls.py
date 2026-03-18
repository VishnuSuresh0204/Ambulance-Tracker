from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from myapp import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.index),
    path('login/', views.login_view),
    path('logout/', views.signout),
    path('register_user/', views.register_user),
    path('register_hospital/', views.register_hospital),
    path('register_ambulance/', views.register_ambulance),

    # Admin
    path('admin_home/', views.admin_home),
    path('admin_view_hospitals/', views.admin_view_hospitals),
    path('admin_hospital_action/', views.admin_hospital_action),
    path('admin_view_ambulances/', views.admin_view_ambulances),
    path('admin_ambulance_action/', views.admin_ambulance_action),
    path('admin_view_users/', views.admin_view_users),
    path('admin_user_action/', views.admin_user_action),
    path('admin_view_feedback/', views.admin_view_feedback),
    path('admin_view_reports/', views.admin_view_reports),

    # Hospital
    path('hospital_home/', views.hospital_home),
    path('hospital_register_ambulance/', views.hospital_register_ambulance),
    path('hospital_add_to_fleet/', views.hospital_add_to_fleet),
    path('hospital_view_ambulances/', views.hospital_view_ambulances),
    path('hospital_ambulance_action/', views.hospital_ambulance_action),
    path('hospital_view_users/', views.hospital_view_users),
    path('hospital_view_emergency_requests/', views.hospital_view_emergency_requests),
    path('hospital_request_action/', views.hospital_request_action),
    path('hospital_view_ambulance_reports/', views.hospital_view_ambulance_reports),

    # Ambulance
    path('ambulance_home/', views.ambulance_home),
    path('ambulance_view_bookings/', views.ambulance_view_bookings),
    path('ambulance_update_status/', views.ambulance_update_status),
    path('ambulance_send_report/', views.ambulance_send_report),
    path('ambulance_toggle_online/', views.ambulance_toggle_online),
    path('ambulance_add_patient_details/', views.ambulance_add_patient_details),

    # User
    path('user_home/', views.user_home),
    path('user_view_ambulances/', views.user_view_ambulances),
    path('user_book_ambulance/', views.user_book_ambulance),
    path('user_view_bookings/', views.user_view_bookings),
    path('user_add_feedback/', views.user_add_feedback),
    path('user_edit_feedback/', views.user_edit_feedback),
    path('user_delete_feedback/', views.user_delete_feedback),
    path('user_view_feedback/', views.user_view_feedback),
    path('user_add_complaint/', views.user_add_complaint),
    path('user_view_complaints/', views.user_view_complaints),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
