from django.conf import settings
from django.db import models
import uuid
from users.models import User
from tinymce.models import HTMLField
from martor.models import MartorField



class Document(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class Course(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    banner = models.URLField(max_length=500, blank=True, null=True)
    instructor = models.ForeignKey(settings.AUTH_USER_MODEL, limit_choices_to={'role': "TEACHER"}, on_delete=models.SET_NULL, blank=True, null=True)

    def save(self, *args, **kwargs):
        print(args)
        return super().save(*args, **kwargs)
    def __str__(self):
        return self.title

class Module(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    course = models.ForeignKey(Course, related_name='modules', on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.title


class Lesson(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module = models.ForeignKey(Module, related_name="lessons", on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    content = HTMLField(blank=True)

    def __str__(self):
        return self.title


class Video(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.OneToOneField(Lesson, related_name="video", on_delete=models.CASCADE)
    thumbnail = models.URLField(blank=True, null=True)
    duration = models.PositiveIntegerField(help_text="Duration in seconds", blank=True, null=True)
    video = models.FileField(upload_to="videos/", blank=True, null=True)

    def __str__(self):
        return f"Video for {self.lesson.title}"


class Enrollment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="enrollments", on_delete=models.CASCADE)
    course = models.ForeignKey("Course", related_name="enrollments", on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("student", "course")  # Prevent duplicate enrollment

    def __str__(self):
        return f"{self.student.email} enrolled in {self.course.title}"

class Assignment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lesson = models.ForeignKey(Lesson, related_name='assignments', on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    due_date = models.DateTimeField()
    attachment = models.FileField(upload_to='assignments', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Assignment: {self.title}"

class Submission(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='assignment_submissions', on_delete=models.CASCADE)
    assignment = models.ForeignKey(Assignment, related_name='assignment_submissions', on_delete=models.CASCADE)
    attachment = models.FileField(upload_to='assignments', blank=True, null=True)
    submitted_on = models.DateTimeField(auto_now_add=True)


class Status(models.TextChoices):
    PENDING = "PENDING", "Pending"
    COMPLETED = "COMPLETED", "Completed"


class YoutubeVideo(models.Model):
    url = models.URLField()
    text = models.TextField(blank=True, null=True)
    summarized_text = models.TextField(blank=True, null=True)
    raw_response = models.JSONField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    audio = models.FileField(upload_to="audios/", blank=True, null=True)

    def delete(self, *args, **kwargs):
        # FileSystemStorage.delete(self, self.audio.file.name)
        self.audio.delete()
        return super().delete(*args, **kwargs)
    



class Problem(models.Model):
    title = models.CharField(max_length=255)
    description = MartorField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class TestCase(models.Model):
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name='test_cases')
    stdin = models.TextField()
    output = models.TextField()

class CodeSubmission(models.Model):
    problem = models.ForeignKey(Problem, on_delete=models.CASCADE, related_name="code_submissions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='code_submissions')
    code = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.problem.title



class SubmissionStatus(models.TextChoices):
    NOT_SUBMITTED = "0", "Not Submitted"
    IN_QUEUE = "1", "In Queue"
    PROCESSING = "2", "Processing"
    ACCEPTED = "3", "Accepted"
    WRONG_ANSWER = "4", "Wrong Answer"
    TIME_LIMIT_EXCEEDED = "5", "Time Limit Exceeded"
    COMPILATION_ERROR = "6", "Compilation Error"
    RUNTIME_ERROR_SIGSEGV = "7", "Runtime Error"
    INTERNAL_ERROR = "13", "Internal Error"
    EXEC_FORMAT_ERROR = "14", "Exec Format Error"

class TestCaseResult(models.Model):
    submission = models.ForeignKey(CodeSubmission, on_delete=models.CASCADE, related_name='testcase_results')
    test_case = models.ForeignKey(TestCase, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, choices=SubmissionStatus.choices, default=SubmissionStatus.NOT_SUBMITTED)

    def __str__(self):
        return self.submission.problem.title