from django.db import models
from ..authentication.models import User
# Create your models here.
from django.db import models
from django.core.validators import RegexValidator
from ..authentication.models import User

pincode_validator = RegexValidator(r'^\d{6}$', 'Enter a valid 6-digit pincode')

class BaseProfile(models.Model):
    address = models.TextField(null=True, blank=True)
    village = models.CharField(max_length=100, null=True, blank=True)
    mandal = models.CharField(max_length=100, null=True, blank=True)
    district = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    pincode = models.CharField(max_length=6, default='500001', validators=[pincode_validator])
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    preferred_language = models.CharField(
        max_length=10,
        choices=[('en', 'English'), ('te', 'Telugu'), ('hi', 'Hindi')],
        default='te',
    )
   

    class Meta:
        abstract = True
class FarmerUser(BaseProfile):
    farmerUser = models.OneToOneField(User, on_delete=models.CASCADE)
    farm_size_acres = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    # primary_variety = models.ForeignKey(
    #     'varieties.MirchiVariety', on_delete=models.SET_NULL, null=True, blank=True
    # )
    bank_account_number = models.CharField(max_length=20, null=True, blank=True)
    bank_ifsc = models.CharField(max_length=11, null=True, blank=True)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.farmerUser.full_name} - {self.state}"


class VendorUser(BaseProfile):  # buyers/traders
    vendorUser = models.OneToOneField(User, on_delete=models.CASCADE)
    business_name = models.CharField(max_length=150, null=True, blank=True)
    gst_number = models.CharField(max_length=15, null=True, blank=True)
    business_type = models.CharField(
        max_length=30,
        choices=[('trader', 'Trader'), ('processor', 'Processor'), ('exporter', 'Exporter'), ('retailer', 'Retailer')],
        null=True, blank=True,
    )
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.vendorUser.full_name} - {self.state}"


class AdminUser(BaseProfile):
    adminUser = models.OneToOneField(User, on_delete=models.CASCADE)
    assigned_region = models.CharField(max_length=100, null=True, blank=True)
    role_level = models.CharField(
        max_length=20,
        choices=[('super_admin', 'Super Admin'), ('regional_admin', 'Regional Admin'), ('reviewer', 'Reviewer')],
        default='reviewer',
    )

    def __str__(self):
        return f"{self.adminUser.full_name} - {self.state}"   
    

