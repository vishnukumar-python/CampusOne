# from django.contrib import admin
from django.contrib import admin
from .models import Department, Course, Semester, Subject,Note,PreviousYearPaper,Assignment,AssignmentSubmission
from .models import Attendance


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'department', 'duration_years')
    list_filter = ('department',)
    search_fields = ('name',)


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ('course', 'number')
    list_filter = ('course',)


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = (
        'code',
        'name',
        'semester',
        'credits',
        'is_active'
    )

    list_filter = (
        'semester',
        'is_active'
    )

    search_fields = (
        'name',
        'code'
    )
@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'subject',
        'uploaded_at',
        'is_active',
    )

    list_filter = (
        'subject',
        'is_active',
    )

    search_fields = (
        'title',
        'subject__name',
        'subject__code',
    )   
@admin.register(PreviousYearPaper)
class PreviousYearPaperAdmin(admin.ModelAdmin):

    list_display = (
        'subject',
        'year',
        'exam_type',
        'uploaded_at',
        'is_active',
    )

    list_filter = (
        'subject',
        'year',
        'exam_type',
    )

    search_fields = (
        'subject__name',
        'subject__code',
        'title',
    ) 
@admin.register(Assignment)
class AssinmentAdmin(admin.ModelAdmin):
    list_display = (
        'title',
        'subject',
        'due_date',
        'is_active',
    )

    list_filter = (
        'subject',
        'is_active',
        'due_date',
    )

    search_fields = (
        'title',
        'subject__name',
        'subject__code',
    )
@admin.register(AssignmentSubmission)
class AssignmentSubmissionAdmin(admin.ModelAdmin):

    list_display = (
        'student',
        'assignment',
        'submitted_at',
        'marks',
        'is_reviewed',
    )

    list_filter = (
        'is_reviewed',
        'assignment',
    )

    search_fields = (
        'student__username',
        'assignment__title',
    )

    autocomplete_fields = (
        'student',
        'assignment',
    )   
@admin.register(Attendance) 
class AttendanceAdmin(admin.ModelAdmin):
    list_display=(
        'student',
        'subject',
        'date',
        'is_present',
    )  
    list_filter=(
        'subject',
        'date',
        'is_present',
    )

# Register your models here.
