from django.db import models
from django.contrib.auth.models import AbstractUser

class Login(AbstractUser):
    userType = models.CharField(max_length=50) # admin / user / hospital / ambulance
    viewPass = models.CharField(max_length=100, null=True, blank=True)

    def __str__(self):
        return self.username

class UserProfile(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=300)
    profile_pic = models.ImageField(upload_to="user_profiles", null=True, blank=True)

    def __str__(self):
        return self.name

class HospitalProfile(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)
    hospital_name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.CharField(max_length=300)
    location = models.CharField(max_length=200) # city/area
    status = models.CharField(max_length=40, default="pending") # pending / approved / rejected / blocked
    hospital_logo = models.ImageField(upload_to="hospital_logos", null=True, blank=True)

    def __str__(self):
        return self.hospital_name

class AmbulanceProfile(models.Model):
    loginid = models.ForeignKey(Login, on_delete=models.CASCADE)
    hospital = models.ForeignKey(HospitalProfile, on_delete=models.CASCADE, null=True, blank=True)
    ambulance_no = models.CharField(max_length=50)
    driver_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    status = models.CharField(max_length=40, default="pending") # pending / approved / blocked (Administrative)
    is_online = models.BooleanField(default=False) # Operational readiness
    trip_status = models.CharField(max_length=40, default="available") # available / on-trip
    current_location = models.CharField(max_length=200, null=True, blank=True)
    license_doc = models.FileField(upload_to="ambulance_docs", null=True, blank=True)
    registration_doc = models.FileField(upload_to="ambulance_docs", null=True, blank=True)

    def __str__(self):
        return f"{self.ambulance_no} ({self.hospital.hospital_name})"

class EmergencyBooking(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    ambulance = models.ForeignKey(AmbulanceProfile, on_delete=models.CASCADE)
    pickup_location = models.CharField(max_length=300)
    description = models.TextField()
    
    # Patient Details (Recorded at pickup)
    patient_name = models.CharField(max_length=200, null=True, blank=True)
    patient_age = models.IntegerField(null=True, blank=True)
    patient_gender = models.CharField(max_length=20, null=True, blank=True)
    initial_condition = models.TextField(null=True, blank=True)
    
    booking_date = models.DateTimeField(auto_now_add=True) # Request Time
    
    # Tracking Timestamps
    accepted_at = models.DateTimeField(null=True, blank=True)
    reached_spot_at = models.DateTimeField(null=True, blank=True)
    picked_up_at = models.DateTimeField(null=True, blank=True)
    reached_hospital_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=50, default="requested") # requested / accepted / on the way / reached incident spot / picked up / reached hospital / completed

    def __str__(self):
        return f"{self.user.name} - {self.ambulance.ambulance_no}"

class AmbulanceReport(models.Model):
    booking = models.ForeignKey(EmergencyBooking, on_delete=models.CASCADE)
    patient_condition = models.TextField()
    vitals = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report for {self.booking.user.name}"

class Feedback(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    booking = models.ForeignKey(EmergencyBooking, on_delete=models.CASCADE, null=True, blank=True)
    message = models.TextField()
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['user', 'booking']

class Complaint(models.Model):
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    subject = models.CharField(max_length=200)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
