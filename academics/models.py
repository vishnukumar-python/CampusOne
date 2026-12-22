# from django.db import models
from django.db import models
from django.db import models
from django.conf import settings


# =========================
# DEPARTMENT
# Example: CSE, IT, ECE
# =========================

class Department(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(
        max_length=20,
        unique=True
    )

    def __str__(self):
        return f"{self.name} ({self.code})"


# =========================
# COURSE / PROGRAM
# Example: B.Tech, BCA, MCA
# =========================

class Course(models.Model):
    name = models.CharField(max_length=100)

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='courses'
    )

    duration_years = models.PositiveIntegerField(
        default=4
    )

    def __str__(self):
        return f"{self.name} - {self.department.code}"


# =========================
# SEMESTER
# =========================

class Semester(models.Model):
    course = models.ForeignKey(
        Course,
        on_delete=models.CASCADE,
        related_name='semesters'
    )

    number = models.PositiveIntegerField()

    class Meta:
        ordering = ['number']

        constraints = [
            models.UniqueConstraint(
                fields=['course', 'number'],
                name='unique_course_semester'
            )
        ]

    def __str__(self):
        return f"{self.course} - Semester {self.number}"


# =========================
# SUBJECT
# =========================

class Subject(models.Model):
    name = models.CharField(max_length=150)

    code = models.CharField(
        max_length=30
    )

    semester = models.ForeignKey(
        Semester,
        on_delete=models.CASCADE,
        related_name='subjects'
    )

    credits = models.PositiveIntegerField(
        default=4
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ['code']

        constraints = [
            models.UniqueConstraint(
                fields=['semester', 'code'],
                name='unique_subject_per_semester'
            )
        ]

    def __str__(self):
        return f"{self.code} - {self.name}"

# Create your models here.
class Note(models.Model):

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='notes'
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    file = models.FileField(
        upload_to='notes/'
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ['-uploaded_at']

    def __str__(self):
        return f"{self.subject.code} - {self.title}"
class PreviousYearPaper(models.Model):

    EXAM_CHOICES = (
        ('mid_sem', 'Mid Semester'),
        ('end_sem', 'End Semester'),
        ('practical', 'Practical'),
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='pyqs'
    )

    title = models.CharField(
        max_length=200
    )

    year = models.PositiveIntegerField()

    exam_type = models.CharField(
        max_length=20,
        choices=EXAM_CHOICES,
        default='end_sem'
    )

    file = models.FileField(
        upload_to='pyqs/'
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ['-year']

    def __str__(self):
        return f"{self.subject.code} - {self.year}"
# =========================
# ASSIGNMENT
# =========================

class Assignment(models.Model):

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name='assignments'
    )

    title = models.CharField(
        max_length=200
    )

    description = models.TextField(
        blank=True
    )

    file = models.FileField(
        upload_to='assignments/',
        blank=True,
        null=True
    )

    due_date = models.DateTimeField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    is_active = models.BooleanField(
        default=True
    )

    class Meta:
        ordering = ['due_date']

    def __str__(self):
        return f"{self.subject.code} - {self.title}"   
# =========================
# ASSIGNMENT SUBMISSION
# =========================

class AssignmentSubmission(models.Model):

    assignment = models.ForeignKey(
        Assignment,
        on_delete=models.CASCADE,
        related_name='submissions'
    )

    student = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='assignment_submissions'
    )

    file = models.FileField(
        upload_to='assignment_submissions/'
    )

    submitted_at = models.DateTimeField(
        auto_now_add=True
    )

    # =====================================
    # TEACHER REVIEW
    # =====================================

    marks = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True
    )

    feedback = models.TextField(
        blank=True
    )

    is_reviewed = models.BooleanField(
        default=False
    )

    reviewed_at = models.DateTimeField(
        blank=True,
        null=True
    )

    class Meta:
        ordering = ['-submitted_at']

        constraints = [
            models.UniqueConstraint(
                fields=['assignment', 'student'],
                name='unique_assignment_submission'
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.assignment.title}"
class Attendance(models.Model):
    student = models.ForeignKey('accounts.User', on_delete=models.CASCADE,
                                 related_name='attendances')
    subject=models.ForeignKey('academics.Subject', on_delete=models.CASCADE,
                                 related_name='attemdance_records')
    date = models.DateField()
    is_present = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.student.username} - {self.subject.name}"
    