import uuid

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.UUIDField(primary_key=True, 
                          default=uuid.uuid4, 
                          editable=False)
    
    email = models.EmailField(unique=True,
                              null=False,
                              blank=False,)
    
    password = models.CharField(max_length=128,
                                null=False,
                                blank=False)
    

    first_name = models.CharField(max_length=30, 
                                  null=False, 
                                  blank=False)

    
    last_name = models.CharField(max_length=30, 
                                 null=False, 
                                 blank=False)
    phone_number = models.CharField(max_length=15,
                                    null=False,
                                    blank=False)
    
    city = models.CharField(max_length=50,
                            null=False,
                            blank=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return self.username
    