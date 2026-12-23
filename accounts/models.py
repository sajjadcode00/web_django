from django.contrib.auth.models import User
from django.db import models

from clinic.models import Clinic


class DoctorQuerySet(models.QuerySet):
    def active(self):
        """Doctors whose linked user account has been approved and activated."""
        return self.filter(user__is_active=True)

    def with_profile(self):
        """Load related objects commonly displayed with a doctor."""
        return self.select_related("user", "clinic")


class DoctorManager(models.Manager.from_queryset(DoctorQuerySet)):
    pass


class PatientQuerySet(models.QuerySet):
    def for_user(self, user):
        return self.filter(user=user)

    def with_user(self):
        return self.select_related("user")


class PatientManager(models.Manager.from_queryset(PatientQuerySet)):
    pass


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    clinic = models.ForeignKey(
        Clinic,
        on_delete=models.SET_NULL,
        null=True,
        related_name="doctors",
    )
    specialty = models.CharField(max_length=100)
    medical_system_number = models.CharField(max_length=20, unique=True)

    objects = DoctorManager()

    def __str__(self):
        full_name = self.user.get_full_name().strip() or self.user.username
        return f"دکتر {full_name} - {self.specialty}"


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    national_id = models.CharField(max_length=10, unique=True)
    phone_number = models.CharField(max_length=11)

    objects = PatientManager()

    def __str__(self):
        return self.user.get_full_name().strip() or self.user.username
