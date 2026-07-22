from django.urls import path
from .views import RegisterUserView,VerifyOtpView,ResendOtpView,LoginUserView,LogoutView,MpinsetView




urlpatterns = [
    path('register/', RegisterUserView.as_view(),name='register-user'),
    path('resend-otp/', ResendOtpView.as_view(),name='resend-otp'),
    path('otp-verify/',VerifyOtpView.as_view(),name='verification-user'),
    path("user-login/",LoginUserView.as_view(),name='logging-user'),
    path("mpin-set/",MpinsetView.as_view(),name='mpinset-user'),

]