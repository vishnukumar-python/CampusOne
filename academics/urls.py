from django.urls import path
from . import views


app_name = 'academics'


urlpatterns = [

    path(
        'subject/<int:subject_id>/',
        views.subject_detail,
        name='subject_detail'
    ),
path(
    'subject/<int:subject_id>/notes/',
    views.subject_notes,
    name='subject_notes'
),  
path(
        "subject/<int:subject_id>/pyqs/",
        views.subject_pyqs,
        name="subject_pyqs",
    ),
path('subject/<int:subject_id>/assignments/', views.subject_assignments, name='subject_assignments'), 
path(
    'assignment/<int:assignment_id>/submit/',
    views.submit_assignment,
    name='submit_assignment'
),  
path("attendance/mark", views.mark_attendance, name="mark_attendance"),
path(
    "attendance/history/",
    views.attendance_history,
    name="attendance_history",
),
path(
    "pyqs/upload/",
    views.upload_pyq,
    name="upload_pyq",
),
path(
    "pyqs/manage/",
    views.manage_pyqs,
    name="manage_pyqs",
),

path(
    "pyq/<int:pyq_id>/delete/",
    views.delete_pyq,
    name="delete_pyq",
),
path(
    "pyq/<int:pyq_id>/edit/",
    views.edit_pyq,
    name="edit_pyq",
),


]