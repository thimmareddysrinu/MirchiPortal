from django.db import models
from django.contrib.auth.models import AbstractBaseUser, AbstractUser, BaseUserManager
from django.core.validators import RegexValidator, validate_email
from django.utils import timezone
from datetime import timedelta
# Create your models here.
class BaseManager(BaseUserManager):
    def create_user(self,phone_number,password=None,**extrafields):
        if not phone_number:
            raise ValueError("phone number is required")
        user=self.model(phone_number=phone_number,**extrafields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)        
        return user
    def create_superuser(self, phone_number, password=None, type_of_user='admin', **extrafields):
        extrafields.setdefault('is_staff', True)
        extrafields.setdefault('is_active', True)
        extrafields.setdefault('is_superuser', True)

        if extrafields.get("is_staff") is not True:
         raise ValueError("superuser must have is_staff=True")
        if extrafields.get("is_active") is not True:
         raise ValueError("superuser must have is_active=True")
        if extrafields.get("is_superuser") is not True:
         raise ValueError("superuser must have is_superuser=True")

        return self.create_user(
        phone_number,
        password,
        type_of_user=type_of_user,   # ✅ keyword, not positional
        **extrafields
    )
    

phone_regex = RegexValidator(regex=r'^\+?1?\d{9,15}$', message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed.")
class User(AbstractUser):
    USER_CHOICES=[
     
        ('admin','Admin'),
        ('farmer','Farmer'),
        ('vendor','Vendor')

    ]
    phone_number=models.CharField(max_length=15,validators=[phone_regex],blank=False,unique=True)
    pin=models.CharField(max_length=256,blank=True)
    type_of_user=models.CharField(max_length=20,choices=USER_CHOICES,default='customer')
    username=None
    
   
    email=models.CharField(max_length=60,blank=True,null=True,validators=[validate_email])
    full_name=models.CharField(max_length=70,blank=True,null=True)
    profile_picture=models.ImageField(upload_to='Users/profile_images')
   
  
    is_staff=models.BooleanField(default=False)
    is_active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    last_login=models.DateTimeField(auto_now=True)
    USERNAME_FIELD='phone_number'
    REQUIRED_FIELDS=[]
    objects=BaseManager()

    class Meta:
        verbose_name='User'
        verbose_name_plural='Users'
    def __str__(self):
        return self.phone_number    


class OneTimePassword(models.Model):
    user=models.ForeignKey(User,on_delete=models.CASCADE,related_name='users') 
    otp=models.CharField(max_length=4)
    purpose=models.CharField(
        choices=[("register",'REGISTER'),("login",'LOGIN'),("restpin",'RESETPIN')],
        default='register'
    )      
    is_used=models.BooleanField(default=False)
    created_at=models.DateTimeField(auto_now_add=True) 
    expiares_at=models.DateTimeField(auto_created=True)

    def save(self,*args,**kwargs):
        if not self.expiares_at:

            self.expiares_at=timezone.now() + timedelta(minutes=120)

        super().save(*args,**kwargs)  
    def is_valid(self):
        return (not self.is_used) and self.expiares_at > timezone.now()    
    def __str__(self):
        return f"{self.user.phone_number} {self.purpose}"