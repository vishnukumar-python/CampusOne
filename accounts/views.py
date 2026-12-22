# from django.contrib.auth import login

from urllib import request
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .forms import StudentSignUpForm
from academics.forms import ReviewSubmissionForm
from academics.models import AssignmentSubmission

from academics.models import (
    Subject,
    Assignment,
    AssignmentSubmission,
    Attendance,
)


def signup_view(request):
    if request.user.is_authenticated:
        return redirect('home')

    if request.method == 'POST':
        form = StudentSignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')

    else:
        form = StudentSignUpForm()

    return render(
        request,
        'accounts/signup.html',
        {'form': form}
    )


def home_view(request):
    return render(request, 'home.html')



def login_view(request):

    if request.user.is_authenticated:
        return redirect('home')

    error = None

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('home')

        else:
            error = 'Invalid username or password.'

    return render(
        request,
        'accounts/login.html',
        {'error': error}
    )


def logout_view(request):

    logout(request)

    return redirect('home')



@login_required

def dashboard_view(request):

    print(
        "USER:",
        request.user.username,
        "ROLE:",
        request.user.role,
        "SEMESTER:",
        request.user.semester
    )

    # =========================
# STUDENT DASHBOARD
# =========================

    if request.user.role == 'student':

        if request.user.semester:
            subjects = request.user.semester.subjects.filter(
                is_active=True
            )
        else:
            subjects = []

        submissions = AssignmentSubmission.objects.filter(
            student=request.user
        ).select_related(
            'assignment',
            'assignment__subject'
        ).order_by(
            '-submitted_at'
      )

        attendance_records = Attendance.objects.filter(
            student=request.user
        ).select_related(
            'subject'
        ).order_by(
            '-date'
        )

        total_classes = attendance_records.count()

        present_classes = attendance_records.filter(
            is_present=True
        ).count()

        attendance_percentage = 0

        if total_classes > 0:
            attendance_percentage = round(
                (present_classes / total_classes) * 100,
                2
            )

        return render(
            request,
            'accounts/student_dashboard.html',
            {
                'subjects': subjects,
                'submissions': submissions,
                'attendance_records': attendance_records,
                'attendance_percentage': attendance_percentage,
                'present_classes': present_classes,
                'total_classes': total_classes,
            }
    )
    # =========================
    # TEACHER DASHBOARD
    # =========================

    elif request.user.role == 'teacher':

        teacher_subject = request.user.subject

        if teacher_subject:

            total_students = teacher_subject.semester.students.filter(
                role='student'
            ).count()

            total_assignments = teacher_subject.assignments.filter(
                is_active=True
            ).count()

            pending_reviews = AssignmentSubmission.objects.filter(
                assignment__subject=teacher_subject,
                is_reviewed=False
            ).count()

            reviewed = AssignmentSubmission.objects.filter(
                assignment__subject=teacher_subject,
                is_reviewed=True
            ).count()

            recent_submissions = AssignmentSubmission.objects.filter(
                assignment__subject=teacher_subject
            ).select_related(
                'student',
                'assignment',
                'assignment__subject',
                'student__semester',
                'student__course',
            ).order_by(
                '-submitted_at'
            )[:10]

            search_query = request.GET.get("q")

            all_submissions = AssignmentSubmission.objects.filter(
                assignment__subject=teacher_subject
            )

            if search_query:
                all_submissions = all_submissions.filter(
                    student__username__icontains=search_query
                )

            all_submissions = all_submissions.select_related(
                'student',
                'assignment',
                'assignment__subject',
                'student__semester',
                'student__course',
            ).order_by(
                '-submitted_at'
            )

        else:

            total_students = 0
            total_assignments = 0
            pending_reviews = 0
            reviewed = 0
            recent_submissions = []
            all_submissions = []

        context = {

            'teacher_subject': teacher_subject,

            'total_students': total_students,

            'total_assignments': total_assignments,

            'pending_reviews': pending_reviews,

            'reviewed': reviewed,

            'recent_submissions': recent_submissions,

            'all_submissions': all_submissions,

        }

        return render(
            request,
            'accounts/teacher_dashboard.html',
            context
        )

    # =========================
    # ADMIN DASHBOARD
    # =========================

    elif request.user.role == 'admin':

        return render(
            request,
            'accounts/admin_dashboard.html'
        )

    return redirect('home')
@login_required
def review_submission(request, submission_id):

    submission = get_object_or_404(
        AssignmentSubmission,
        id=submission_id
    )

    if request.user.role != "teacher":
        return redirect("home")

    if request.method == "POST":

        form = ReviewSubmissionForm(
            request.POST,
            instance=submission
        )

        if form.is_valid():

            review = form.save(commit=False)

            if review.is_reviewed:
                review.reviewed_at = timezone.now()

            review.save()

            return redirect("accounts:dashboard")

    else:

        form = ReviewSubmissionForm(
            instance=submission
        )

    return render(
        request,
        "academics/review_submission.html",
        {
            "submission": submission,
            "form": form,
        }
    )