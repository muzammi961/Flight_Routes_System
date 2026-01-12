from django.db import models

class Airport(models.Model):
    code = models.CharField(max_length=10, unique=True)
    position = models.CharField(max_length=50, help_text="Position in tree")
    duration = models.IntegerField(help_text="Flight duration in minutes")
    left = models.ForeignKey('self', null=True, blank=True, related_name='left_child', on_delete=models.SET_NULL)
    right = models.ForeignKey('self', null=True, blank=True, related_name='right_child', on_delete=models.SET_NULL)
    def __str__(self):
        return f"{self.code} (Duration: {self.duration})"
    class Meta:
        ordering = ['code']