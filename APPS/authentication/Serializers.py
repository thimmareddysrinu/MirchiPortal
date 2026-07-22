from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model=User
        fields=['phone_number','email',"full_name",'type_of_user']
    def create(self,validated_data):
        phone_number=validated_data.get("phone_number")   
        full_name=validated_data.get("full_name")   
        email=validated_data.get("email")   
        type_of_user=validated_data.get("type_of_user")  
        user=User.objects.create_user(
            phone_number=phone_number,
            full_name=full_name,
            email=email,
            type_of_user=type_of_user,
            is_active=False
        )
        return user
class UserLoginSerializer(serializers.Serializer):
    phone_number=serializers.CharField(required=True)
    mpin=serializers.CharField(required=True)
    def validate(self,attrs):
        phone_number=attrs["phone_number"]
        mpin=attrs['mpin']
        try:
            user=User.objects.get(phone_number=phone_number)
            if not user.check_password(mpin):
                raise serializers.ValidationError("invalid mpin ")
            attrs['user']=user
            return attrs
        except User.DoesNotExist:
            raise serializers.ValidationError("User not found")   

UserLogin=UserLoginSerializer

