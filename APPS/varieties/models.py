from django.db import models



class MirchiVariety(models.Model):  # singular class name is Django convention
    name = models.CharField(max_length=150, unique=True)
    local_name = models.CharField(max_length=150, null=True, blank=True)  # Telugu/regional name
    code = models.CharField(max_length=20, unique=True, null=True, blank=True)  # e.g. "GNT-SNM" for scraper matching

    variety_type = models.CharField(
        max_length=30,
        choices=[
            ('dried', 'Dried'),
            ('fresh', 'Fresh'),
            ('powder', 'Powder'),
        ],
        default='dried',
    )

    heat_level = models.CharField(
        max_length=20,
        choices=[
            ('mild', 'Mild'),
            ('medium', 'Medium'),
            ('hot', 'Hot'),
            ('extra_hot', 'Extra Hot'),
        ],
        null=True, blank=True,
    )
    scoville_min = models.IntegerField(null=True, blank=True)  # Scoville Heat Units range
    scoville_max = models.IntegerField(null=True, blank=True)

    color = models.CharField(max_length=50, null=True, blank=True)  # e.g. "deep red", "orange-red"
    grade = models.CharField(max_length=20, null=True, blank=True)  # quality grade if applicable

    primary_growing_region = models.CharField(max_length=100, null=True, blank=True)  # e.g. "Guntur, AP"

    default_unit = models.CharField(
        max_length=20,
        choices=[('quintal', 'Quintal'), ('kg', 'Kilogram'), ('ton', 'Ton')],
        default='quintal',
    )

    image = models.ImageField(upload_to='varieties/', null=True, blank=True)
    description = models.TextField(null=True, blank=True)

    # These two matter specifically for your LangGraph normalize_node
    aliases = models.JSONField(default=list, blank=True)  # e.g. ["Guntur Sannam", "Sannam S4", "334"]

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Mirchi Varieties"
        ordering = ['name']

    def __str__(self):
        return self.name
    
    
    # def llm_add__variety(sender):   