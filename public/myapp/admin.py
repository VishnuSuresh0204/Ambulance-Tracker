from django.contrib import admin
from .models import *

# Register your models here.
admin.site.register(Login)
admin.site.register(UserProfile)
admin.site.register(HospitalProfile)
admin.site.register(AmbulanceProfile)
admin.site.register(EmergencyBooking)
admin.site.register(AmbulanceReport)
admin.site.register(Feedback)
admin.site.register(Complaint)
