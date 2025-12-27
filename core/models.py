from django.db import models

# Create your models here.
class Role(models.Model):
    name = models.CharField(max_length=255)

    def __str__(self):
        return self.name

class User(models.Model):
    email = models.EmailField(max_length=255)
    password_hash = models.TextField()
    role = models.ForeignKey(
        to=Role, 
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.email

class Job(models.Model):
    client = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    budget = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class JobApplication(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    freelancer = models.ForeignKey(User, on_delete=models.CASCADE)
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.freelancer.email} → {self.job.title}"

