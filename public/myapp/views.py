from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from .models import *
from datetime import datetime

# Helper function to check if user is logged in
def require_login(request, redirect_url="/login"):
    if "lid" not in request.session:
        messages.error(request, "Please log in to access this page")
        return redirect(redirect_url)
    return None

def index(request):
    logout(request)
    return render(request, "index.html")

def login_view(request):
    if request.method == "POST":
        u = request.POST.get("username")
        p = request.POST.get("password")
        user = authenticate(username=u, password=p)
        if user:
            if user.userType == "admin":
                login(request, user)
                request.session["lid"] = user.id
                return redirect("/admin_home")
            elif user.userType == "user":
                login(request, user)
                request.session["lid"] = user.id
                return redirect("/user_home")
            elif user.userType == "hospital":
                h = HospitalProfile.objects.get(loginid=user)
                if h.status == "approved":
                    login(request, user)
                    request.session["lid"] = user.id
                    return redirect("/hospital_home")
                else:
                    messages.error(request, f"Account {h.status}")
                    return redirect("/login")
            elif user.userType == "ambulance":
                a = AmbulanceProfile.objects.get(loginid=user)
                if a.status == "approved":
                    login(request, user)
                    request.session["lid"] = user.id
                    return redirect("/ambulance_home")
                else:
                    messages.error(request, f"Access denied. Account status: {a.status}")
                    return redirect("/login")
        else:
            messages.error(request, "Invalid username or password")
            return redirect("/login")
    return render(request, "login.html")

def signout(request):
    logout(request)
    return redirect("/")

# ================= REGISTRATION =================

def register_user(request):
    if request.method == "POST":
        u = request.POST.get("username")
        p = request.POST.get("password")
        n = request.POST.get("name")
        e = request.POST.get("email")
        ph = request.POST.get("phone")
        ad = request.POST.get("address")
        pic = request.FILES.get("profile_pic")

        if Login.objects.filter(username=u).exists():
            messages.error(request, "Username already exists")
            return redirect("/register_user")
        
        l = Login.objects.create_user(username=u, password=p, userType="user", viewPass=p)
        UserProfile.objects.create(loginid=l, name=n, email=e, phone=ph, address=ad, profile_pic=pic)
        messages.success(request, "Registration successful")
        return redirect("/login")
    return render(request, "user_register.html")

def register_hospital(request):
    if request.method == "POST":
        u = request.POST.get("username")
        p = request.POST.get("password")
        n = request.POST.get("hospital_name")
        e = request.POST.get("email")
        ph = request.POST.get("phone")
        ad = request.POST.get("address")
        loc = request.POST.get("location")
        logo = request.FILES.get("logo")

        if Login.objects.filter(username=u).exists():
            messages.error(request, "Username already exists")
            return redirect("/register_hospital")
        
        l = Login.objects.create_user(username=u, password=p, userType="hospital", viewPass=p)
        HospitalProfile.objects.create(loginid=l, hospital_name=n, email=e, phone=ph, address=ad, location=loc, hospital_logo=logo)
        messages.success(request, "Registration successful. Wait for admin approval.")
        return redirect("/login")
    return render(request, "hospital_register.html")

def register_ambulance(request):
    h = HospitalProfile.objects.filter(status="approved")
    if request.method == "POST":
        u = request.POST.get("username")
        p = request.POST.get("password")
        hid = request.POST.get("hospital") # Can be empty now
        ano = request.POST.get("ambulance_no")
        dn = request.POST.get("driver_name")
        ph = request.POST.get("phone")
        lic = request.FILES.get("license")
        reg = request.FILES.get("registration_doc")

        if Login.objects.filter(username=u).exists():
            messages.error(request, "Username already exists")
            return redirect("/register_ambulance")
        
        l = Login.objects.create_user(username=u, password=p, userType="ambulance", viewPass=p)
        
        # Determine status: available if hospital picked, pending if independent
        initial_status = "pending"
        ambulance_hospital = None
        if hid:
            ambulance_hospital = HospitalProfile.objects.get(id=hid)
            # If they picked a hospital, it's pending their approval
            initial_status = "pending"

        AmbulanceProfile.objects.create(
            loginid=l, 
            hospital=ambulance_hospital, 
            ambulance_no=ano, 
            driver_name=dn, 
            phone=ph, 
            license_doc=lic, 
            registration_doc=reg,
            status=initial_status,
            is_online=False,
            trip_status="available"
        )
        messages.success(request, "Registration successful. Welcome to the network.")
        return redirect("/login")
    return render(request, "ambulance_register.html", {"hospitals": h})

# ================= ADMIN VIEWS =================

def admin_home(request):
    return render(request, "ADMIN/admin_home.html")

def admin_view_hospitals(request):
    h = HospitalProfile.objects.all()
    return render(request, "ADMIN/view_hospitals.html", {"val": h})

def admin_hospital_action(request):
    id = request.GET.get("id")
    act = request.GET.get("act")
    h = HospitalProfile.objects.get(id=id)
    h.status = act
    h.save()
    return redirect("/admin_view_hospitals")

def admin_view_ambulances(request):
    a = AmbulanceProfile.objects.all()
    return render(request, "ADMIN/view_ambulances.html", {"val": a})

def admin_ambulance_action(request):
    id = request.GET.get("id")
    act = request.GET.get("act") # blocked / available
    if act == "available":
        act = "approved"
    a = AmbulanceProfile.objects.get(id=id)
    a.status = act
    a.save()
    return redirect("/admin_view_ambulances")

def admin_view_users(request):
    u = UserProfile.objects.all()
    return render(request, "ADMIN/view_users.html", {"val": u})

def admin_user_action(request):
    # AbstractUser doesn't have status, but we could handle it via is_active
    id = request.GET.get("id")
    act = request.GET.get("act") # block / unblock
    u = UserProfile.objects.get(id=id)
    l = u.loginid
    l.is_active = (act == "unblock")
    l.save()
    return redirect("/admin_view_users")

def admin_view_feedback(request):
    f = Feedback.objects.all().order_by("-created_at")
    return render(request, "ADMIN/view_feedback.html", {"val": f})

def admin_view_reports(request):
    c = Complaint.objects.all().order_by("-created_at")
    return render(request, "ADMIN/view_reports.html", {"val": c})

# ================= HOSPITAL VIEWS =================

def hospital_home(request):
    return render(request, "HOSPITAL/hospital_home.html")

def hospital_register_ambulance(request):
    # This view now shows ambulances NOT YET assigned to any hospital
    a = AmbulanceProfile.objects.filter(hospital__isnull=True)
    return render(request, "HOSPITAL/register_ambulance.html", {"available_units": a})

def hospital_add_to_fleet(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    aid = request.GET.get("id")
    h = HospitalProfile.objects.get(loginid_id=request.session["lid"])
    a = AmbulanceProfile.objects.get(id=aid)
    a.hospital = h
    a.status = "available" # Immediately active when recruited by hospital
    a.save()
    messages.success(request, f"Unit {a.ambulance_no} added to your fleet")
    return redirect("/hospital_view_ambulances")

def hospital_view_ambulances(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    h = HospitalProfile.objects.get(loginid_id=request.session["lid"])
    a = AmbulanceProfile.objects.filter(hospital=h)
    stats = {
        "pending": a.filter(status="pending").count(),
        "active": a.filter(status="approved").count(),
        "total": a.count()
    }
    return render(request, "HOSPITAL/view_ambulances.html", {"val": a, "stats": stats})

def hospital_ambulance_action(request):
    id = request.GET.get("id")
    act = request.GET.get("act") # approved / rejected / blocked / available
    if act == "available":
        act = "approved"
    a = AmbulanceProfile.objects.get(id=id)
    a.status = act
    a.save()
    return redirect("/hospital_view_ambulances")

def hospital_view_users(request):
    u = UserProfile.objects.all()
    return render(request, "HOSPITAL/view_users.html", {"val": u})

def hospital_view_emergency_requests(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    h = HospitalProfile.objects.get(loginid_id=request.session["lid"])
    r = EmergencyBooking.objects.filter(ambulance__hospital=h).order_by("-booking_date")
    return render(request, "HOSPITAL/view_requests.html", {"val": r})

def hospital_request_action(request):
    id = request.GET.get("id")
    act = request.GET.get("act") # accepted / rejected
    r = EmergencyBooking.objects.get(id=id)
    r.status = act
    r.save()
    if act == "rejected":
        a = r.ambulance
        a.status = "available"
        a.save()
    return redirect("/hospital_view_emergency_requests")

def hospital_view_ambulance_reports(request):
    id = request.GET.get("id") # Booking ID
    r = AmbulanceReport.objects.filter(booking_id=id)
    return render(request, "HOSPITAL/view_reports.html", {"val": r})

# ================= AMBULANCE VIEWS =================

def ambulance_home(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    a = AmbulanceProfile.objects.get(loginid_id=request.session["lid"])
    return render(request, "AMBULANCE/ambulance_home.html", {"a": a})

def ambulance_toggle_online(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    a = AmbulanceProfile.objects.get(loginid_id=request.session["lid"])
    a.is_online = not a.is_online
    a.save()
    messages.success(request, f"Ambulance is now {'Online' if a.is_online else 'Offline'}")
    return redirect("/ambulance_home")

def ambulance_view_bookings(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    a = AmbulanceProfile.objects.get(loginid_id=request.session["lid"])
    b = EmergencyBooking.objects.filter(ambulance=a).order_by("-booking_date")
    return render(request, "AMBULANCE/view_bookings.html", {"val": b})

def ambulance_update_status(request):
    from django.utils import timezone
    id = request.GET.get("id")
    st = request.GET.get("st")
    b = EmergencyBooking.objects.get(id=id)
    b.status = st
    
    if st == "accepted":
        b.accepted_at = timezone.now()
    elif st == "reached incident spot":
        b.reached_spot_at = timezone.now()
    elif st == "picked_up": # Transitioned via patient info form usually, but keeping st for consistency
        b.picked_up_at = timezone.now()
    elif st == "reached hospital":
        b.reached_hospital_at = timezone.now()
    elif st == "completed":
        b.completed_at = timezone.now()
    
    b.save()
    
    # Update ambulance profile status too
    a = b.ambulance
    if st == "completed":
        a.trip_status = "available"
    else:
        a.trip_status = "on-trip"
    a.save()
    return redirect("/ambulance_view_bookings")

def ambulance_send_report(request):
    from django.utils import timezone
    bid = request.GET.get("id")
    if request.method == "POST":
        cond = request.POST.get("condition")
        vit = request.POST.get("vitals")
        
        # Create report
        AmbulanceReport.objects.create(booking_id=bid, patient_condition=cond, vitals=vit)
        
        # Update booking status to completed
        b = EmergencyBooking.objects.get(id=bid)
        b.status = "completed"
        b.completed_at = timezone.now()
        b.save()
        
        # Update ambulance status to available
        a = b.ambulance
        a.trip_status = "available"
        a.save()
        
        messages.success(request, "Report sent and mission completed")
        return redirect("/ambulance_view_bookings")
    return render(request, "AMBULANCE/send_report.html", {"bid": bid})

def ambulance_add_patient_details(request):
    from django.utils import timezone
    if request.method == "POST":
        id = request.POST.get("id")
        name = request.POST.get("patient_name")
        age = request.POST.get("patient_age")
        gender = request.POST.get("patient_gender")
        cond = request.POST.get("initial_condition")
        
        b = EmergencyBooking.objects.get(id=id)
        b.patient_name = name
        b.patient_age = age
        b.patient_gender = gender
        b.initial_condition = cond
        b.status = "picked up"
        b.picked_up_at = timezone.now()
        b.save()
        
        # Ensure ambulance is still on-trip
        a = b.ambulance
        a.trip_status = "on-trip"
        a.save()
        
        messages.success(request, "Patient details recorded. Proceeding to hospital.")
        return redirect("/ambulance_view_bookings")
    
    id = request.GET.get("id")
    return render(request, "AMBULANCE/add_patient_details.html", {"id": id})

# ================= USER VIEWS =================

def user_home(request):
    return render(request, "USER/user_home.html")

def user_view_ambulances(request):
    a = AmbulanceProfile.objects.filter(status="approved", is_online=True, trip_status="available")
    return render(request, "USER/view_ambulances.html", {"val": a})

def user_book_ambulance(request):
    aid = request.GET.get("aid")
    if request.method == "POST":
        loc = request.POST.get("location")
        desc = request.POST.get("description")
        try:
            u = UserProfile.objects.get(loginid_id=request.session["lid"])
        except UserProfile.DoesNotExist:
            messages.error(request, "User profile not found. Please log in as a patient.")
            return redirect("/login")

        
        if not aid:
            messages.error(request, "Invalid Ambulance Selection")
            return redirect("/user_view_ambulances")
            
        try:
            a = AmbulanceProfile.objects.get(id=aid)
        except AmbulanceProfile.DoesNotExist:
            messages.error(request, "Ambulance not found")
            return redirect("/user_view_ambulances")
        EmergencyBooking.objects.create(user=u, ambulance=a, pickup_location=loc, description=desc)
        
        # Mark ambulance as "on-trip" (pending request)
        a.trip_status = "on-trip"
        a.save()
        
        messages.success(request, "Request sent")
        return redirect("/user_view_bookings")
    amb = None
    if aid:
        try:
            amb = AmbulanceProfile.objects.get(id=aid)
        except AmbulanceProfile.DoesNotExist:
            pass
            
    return render(request, "USER/book_ambulance.html", {"aid": aid, "amb": amb})

def user_view_bookings(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    u = UserProfile.objects.get(loginid_id=request.session["lid"])
    bookings = EmergencyBooking.objects.filter(user=u).order_by("-booking_date")
    
    # Annotate each booking with feedback status
    for booking in bookings:
        booking.has_feedback = Feedback.objects.filter(user=u, booking=booking).exists()
    
    return render(request, "USER/view_bookings.html", {"val": bookings})

def user_add_feedback(request):
    try:
        u = UserProfile.objects.get(loginid_id=request.session["lid"])
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found")
        return redirect("/login")
    
    booking_id = request.GET.get("booking_id")
    if not booking_id:
        messages.error(request, "No booking specified")
        return redirect("/user_view_bookings")
    
    try:
        booking = EmergencyBooking.objects.get(id=booking_id, user=u)
    except EmergencyBooking.DoesNotExist:
        messages.error(request, "Booking not found")
        return redirect("/user_view_bookings")
    
    # Check if booking is completed
    if booking.status not in ["reached hospital", "completed"]:
        messages.error(request, "Feedback can only be provided after reaching the hospital or completing the trip.")
        return redirect("/user_view_bookings")
    
    # Check if feedback already exists
    existing = Feedback.objects.filter(user=u, booking=booking).first()
    if existing:
        messages.info(request, "You already submitted feedback for this service. You can edit it.")
        return redirect(f"/user_edit_feedback/?id={existing.id}")
    
    if request.method == "POST":
        msg = request.POST.get("message")
        rt = request.POST.get("rating")
        Feedback.objects.create(user=u, booking=booking, message=msg, rating=rt)
        messages.success(request, "Feedback submitted successfully!")
        return redirect("/user_view_bookings")
    
    return render(request, "USER/add_feedback.html", {"booking": booking})

def user_edit_feedback(request):
    try:
        u = UserProfile.objects.get(loginid_id=request.session["lid"])
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found")
        return redirect("/login")
    
    feedback_id = request.GET.get("id")
    try:
        feedback = Feedback.objects.get(id=feedback_id, user=u)
    except Feedback.DoesNotExist:
        messages.error(request, "Feedback not found")
        return redirect("/user_view_feedback")
    
    if request.method == "POST":
        feedback.message = request.POST.get("message")
        feedback.rating = request.POST.get("rating")
        feedback.save()
        messages.success(request, "Feedback updated successfully!")
        return redirect("/user_view_feedback")
    
    return render(request, "USER/edit_feedback.html", {"feedback": feedback})

def user_delete_feedback(request):
    try:
        u = UserProfile.objects.get(loginid_id=request.session["lid"])
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found")
        return redirect("/login")
    
    feedback_id = request.GET.get("id")
    try:
        feedback = Feedback.objects.get(id=feedback_id, user=u)
        feedback.delete()
        messages.success(request, "Feedback deleted successfully!")
    except Feedback.DoesNotExist:
        messages.error(request, "Feedback not found")
    
    return redirect("/user_view_feedback")

def user_add_complaint(request):
    try:
        u = UserProfile.objects.get(loginid_id=request.session["lid"])
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found")
        return redirect("/login")

    # Check if user has any completed trips or reached hospital
    has_trip = EmergencyBooking.objects.filter(user=u, status__in=["reached hospital", "completed"]).exists()
    if not has_trip:
        messages.error(request, "Complaints can only be filed after the ambulance reaches its destination.")
        return redirect("/user_home")

    if request.method == "POST":
        sub = request.POST.get("subject")
        msg = request.POST.get("message")
        Complaint.objects.create(user=u, subject=sub, message=msg)
        messages.success(request, "Report/Complaint filed")
        return redirect("/user_home")
    return render(request, "USER/add_complaint.html")

def user_view_feedback(request):
    try:
        u = UserProfile.objects.get(loginid_id=request.session["lid"])
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found")
        return redirect("/login")
    f = Feedback.objects.filter(user=u).order_by("-created_at")
    return render(request, "USER/view_feedback.html", {"val": f})

def user_view_complaints(request):
    auth_check = require_login(request)
    if auth_check: return auth_check
    
    try:
        u = UserProfile.objects.get(loginid_id=request.session["lid"])
    except UserProfile.DoesNotExist:
        messages.error(request, "User profile not found")
        return redirect("/login")
    c = Complaint.objects.filter(user=u).order_by("-created_at")
    return render(request, "USER/view_reports.html", {"val": c})
