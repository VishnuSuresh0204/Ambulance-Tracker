from django.test import TestCase, Client
from django.urls import reverse
from .models import *

class AmbulanceBookingTest(TestCase):
    def setUp(self):
        self.client = Client()
        
        # Create a dummy login to shift IDs
        Login.objects.create_user(username='dummy', password='password', userType='other')
        
        self.login = Login.objects.create_user(username='testuser', password='password', userType='user')
        self.user_profile = UserProfile.objects.create(loginid=self.login, name='Test User')
        
        self.h_login = Login.objects.create_user(username='testhospital', password='password', userType='hospital')
        self.hospital = HospitalProfile.objects.create(loginid=self.h_login, hospital_name='Test Hospital', status='approved')
        
        self.a_login = Login.objects.create_user(username='testamb', password='password', userType='ambulance')
        self.ambulance = AmbulanceProfile.objects.create(
            loginid=self.a_login, ambulance_no='AMB123', hospital=self.hospital, 
            status='approved', is_online=True, trip_status='available'
        )

    def test_user_book_ambulance_post_valid(self):
        # Log in the user
        self.client.login(username='testuser', password='password')
        session = self.client.session
        session['lid'] = self.login.id
        session.save()
        
        # Post a booking
        response = self.client.post(f'/user_book_ambulance/?aid={self.ambulance.id}', {
            'location': 'Kochi',
            'description': 'Emergency'
        })
        
        # Check if booking was created
        self.assertEqual(EmergencyBooking.objects.count(), 1)
        self.assertEqual(response.status_code, 302) # Redirect to view bookings
        self.ambulance.refresh_from_db()
        self.assertEqual(self.ambulance.trip_status, 'on-trip')

    def test_user_book_ambulance_post_invalid_id(self):
        self.client.login(username='testuser', password='password')
        session = self.client.session
        session['lid'] = self.login.id
        session.save()
        
        # Post with invalid ID
        response = self.client.post('/user_book_ambulance/?aid=999', {
            'location': 'Kochi',
            'description': 'Emergency'
        })
        
    def test_driver_workflow(self):
        # 1. User books
        self.client.login(username='testuser', password='password')
        session = self.client.session
        session['lid'] = self.login.id
        session.save()
        self.client.post(f'/user_book_ambulance/?aid={self.ambulance.id}', {'location': 'Kochi', 'description': 'Accident'})
        booking = EmergencyBooking.objects.get(user=self.user_profile)
        self.assertEqual(booking.status, 'requested')

        # 2. Driver logs in and accepts
        self.client.login(username='testamb', password='password')
        session = self.client.session
        session['lid'] = self.a_login.id
        session.save()
        
        self.client.get(f'/ambulance_update_status/?id={booking.id}&st=accepted')
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'accepted')
        self.ambulance.refresh_from_db()
        self.assertEqual(self.ambulance.trip_status, 'on-trip')

        # 3. Driver starts trip
        self.client.get(f'/ambulance_update_status/?id={booking.id}&st=ongoing')
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'ongoing')
        self.ambulance.refresh_from_db()
        self.assertEqual(self.ambulance.trip_status, 'on-trip')

        # 4. Driver completes trip
        self.client.get(f'/ambulance_update_status/?id={booking.id}&st=completed')
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'completed')
        self.ambulance.refresh_from_db()
        self.assertEqual(self.ambulance.trip_status, 'available')
