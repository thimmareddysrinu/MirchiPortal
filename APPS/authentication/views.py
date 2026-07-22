from rest_framework_simplejwt.exceptions import TokenError


from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
from django.utils.decorators import method_decorator
from django_ratelimit.decorators import ratelimit
from rest_framework_simplejwt.tokens import RefreshToken


# Internal relative model and serializer imports
from .Serializers import UserSerializer, UserLoginSerializer
from .Services.twilioService import send_otp, OTPSendError
from .models import OneTimePassword

# Core User & Profile relations from your relative users module
from ..users.models import User, FarmerUser, AdminUser, VendorUser


@method_decorator(ratelimit(key='ip', rate='5/m', block=True), name='post')
class RegisterUserView(APIView):
    permission_classes = [AllowAny]
   
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        phone_number = serializer.validated_data.get("phone_number")

        try:
            with transaction.atomic():
                user = serializer.save()
                send_otp(user, purpose="register")
        except OTPSendError as e:
            return Response(
                {"error": f"Could not send OTP: {e}"},
                status=status.HTTP_502_BAD_GATEWAY,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            {"message": "Registered. OTP sent to your phone.", "phone_number": phone_number},
            status=status.HTTP_201_CREATED,
        )


@method_decorator(ratelimit(key='ip', rate='5/m', block=True), name='post')
class ResendOtpView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        phone_number = request.data.get("phone_number")
        purpose = request.data.get("purpose", "register")

        if not phone_number:
            return Response({"error": "phone number is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            return Response(
                {"error": "user does not exist with this phone number"},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            send_otp(user, purpose=purpose)
        except OTPSendError as e:
            return Response({"error": f"Could not send OTP: {e}"}, status=status.HTTP_502_BAD_GATEWAY)

        return Response({"message": "OTP resent."}, status=status.HTTP_200_OK)


@method_decorator(ratelimit(key='ip', rate='5/m', block=True), name='post')
class VerifyOtpView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        phone_number = request.data.get("phone_number")
        otp = request.data.get("otp")

        if not otp or not phone_number:
            return Response(
                {"message": "OTP and phone number are required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            return Response(
                {"error": "user does not exist with this phone number"},
                status=status.HTTP_404_NOT_FOUND,
            )

        otp_object = (
            OneTimePassword.objects
            .filter(user=user, otp=otp, is_used=False, purpose="register")
            .order_by("-created_at")
            .first()
        )

        if not otp_object or not otp_object.is_valid():
            return Response({"message": "Invalid or expired OTP"}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            otp_object.is_used = True
            otp_object.save(update_fields=['is_used'])
            
            if not user.is_active:
                user.is_active = True
                user.save(update_fields=['is_active'])
            
            # 🟢 FIXED: Automatically instantiates profiles securely upon validation
            self._create_role_profile(user)
            otp_object.delete()

        refresh = RefreshToken.for_user(user)
        return Response({
            "message": "OTP verified successfully. You can now set your MPIN.",
            "access": str(refresh.access_token),
            "refresh": str(refresh),
        }, status=status.HTTP_200_OK)

    def _create_role_profile(self, user):
        # 🟢 FIXED: Safe lookup attributes tracking against type_of_user string
        if user.type_of_user == 'farmer':
            FarmerUser.objects.get_or_create(farmerUser=user)
        elif user.type_of_user == 'vendor':
            VendorUser.objects.get_or_create(vendorUser=user)
        elif user.type_of_user == 'admin':
            AdminUser.objects.get_or_create(adminUser=user)


class MpinsetView(APIView):
    # 🟢 FIXED: Requires valid JWT Access Token gained from verification endpoint
    permission_classes = [IsAuthenticated]

    def post(self, request):
        mpin = request.data.get('mpin')

        if not mpin or not mpin.isdigit() or len(mpin) != 4:
            return Response(
                {"message": "MPIN must be exactly 4 numeric digits"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # 🟢 FIXED: Uses request context user instead of an insecure raw parameter lookup
        user = request.user
        user.set_password(mpin)
        user.save()
        
        return Response(
            {"message": "MPIN created successfully"},
            status=status.HTTP_200_OK
        )


class LoginUserView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = UserLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)

        profile_data = self.__get_profile_data(user)
        return Response({
            "message": "Login successful",
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "phone_number": user.phone_number,
                "role": user.type_of_user,
                "full_name": user.full_name,
                "profile": profile_data
            }
        }, status=status.HTTP_200_OK)

    # def __get_profile_data(self, user):
        # try:
        #     if user.type_of_user == 'farmer':
        #         profile = FarmerUser.objects.filter(farmerUser=user).first()
        #         if profile:
        #             return {
        #                 "address":profile.address,
        #                 "mandal":profile.mandal,
        #                 "pincode":profile.pincode,
        #                 "state":profile.state,


        #             }
        #     elif user.type_of_user == 'admin':
        #         profile = AdminUser.objects.filter(user=user).first()
        #         if profile:
        #             return {
        #                 "address":profile.address,
        #                 "mandal":profile.mandal,
        #                 "pincode":profile.pincode,
        #                 "state":profile.state,


        #             }
        #     elif user.type_of_user == 'vendor':
        #         profile = VendorUser.objects.filter(user=user).first()
        #         if profile:
        #             return {
        #                 "address":profile.address,
        #                 "mandal":profile.mandal,
        #                 "pincode":profile.pincode,
        #                 "state":profile.state,


        #             }
        #     else:
        #         profile = None
    def __get_profile_data(self, user):
     model_map = {
        'farmer': (FarmerUser, 'farmerUser'),
        'admin': (AdminUser, 'adminUser'),
        'vendor': (VendorUser, 'vendorUser'),
    }

     entry = model_map.get(user.type_of_user)
     if not entry:
        return {"error": f"Unknown user type: {user.type_of_user}"}

     model, fk_field = entry
     print(model,fk_field)

     try:
        profile = model.objects.filter(**{fk_field: user}).first()
     except Exception as e:
        return {"error": str(e)}

    # Common fields shared by all profile types (from BaseProfile)
     base_fields = [
        "address", "village", "mandal", "district", "state", "pincode",
        "latitude", "longitude", "preferred_language",
    ]

     if not profile:
        return {field: None for field in base_fields}

     data = {field: getattr(profile, field) for field in base_fields}

    # Role-specific extras
     if user.type_of_user == 'farmer':
        data.update({
            "farm_size_acres": profile.farm_size_acres,
            "primary_variety": profile.primary_variety_id,
            "rating": profile.rating,
        })
     elif user.type_of_user == 'vendor':
        data.update({
            "business_name": profile.business_name,
            "gst_number": profile.gst_number,
            "business_type": profile.business_type,
            "rating": profile.rating,
        })
     elif user.type_of_user == 'admin':
        data.update({
            "assigned_region": profile.assigned_region,
            "role_level": profile.role_level,
        })

     return data


class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get("refresh")
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response({"message": "Logout successful"}, status=status.HTTP_205_RESET_CONTENT)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

    permission_classes = [IsAuthenticated]
    def post(self,request):
        try:
            refresh=request.data["refresh"]
            token=RefreshToken(refresh)
            token.blacklist()
        except(KeyError,TokenError):
            return Response({"error":'valid token required'},status=status.HTTP_404_NOT_FOUND)

        return Response({"message":"log out "},status=status.HTTP_200_OK) 