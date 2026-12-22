from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required


from .forms import AssignmentSubmissionForm
from django.utils import timezone
from .forms import ReviewSubmissionForm
from .forms import AttendanceForm
from .models import (
    Subject,
    Assignment,
    AssignmentSubmission,
    Attendance
)
from .models import Note, PreviousYearPaper
from .forms import NoteForm,PYQForm



# =========================================
# SUBJECT DETAIL
# =========================================

@login_required
def subject_detail(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id,
        is_active=True
    )

    # Student sirf apne semester ka subject access kar sake
    if (
        request.user.role == 'student'
        and request.user.semester_id != subject.semester_id
    ):
        return render(
            request,
            'academics/access_denied.html',
            status=403
        )

    notes = subject.notes.filter(
        is_active=True
    )

    pyqs = subject.pyqs.filter(
        is_active=True
    )

    context = {
        'subject': subject,
        'notes': notes,
        'pyqs': pyqs,
    }

    return render(
        request,
        'academics/subject_detail.html',
        context
    )


# =========================================
# SUBJECT NOTES
# =========================================

@login_required
def subject_notes(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id,
        is_active=True
    )

    if (
        request.user.role == 'student'
        and request.user.semester_id != subject.semester_id
    ):
        return render(
            request,
            'academics/access_denied.html',
            status=403
        )

    notes = subject.notes.filter(
        is_active=True
    )

    context = {
        'subject': subject,
        'notes': notes,
    }

    return render(
        request,
        'academics/subject_notes.html',
        context
    )


# =========================================
# SUBJECT PYQs
# =========================================

@login_required
def subject_pyqs(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id,
        is_active=True
    )

    if (
        request.user.role == 'student'
        and request.user.semester_id != subject.semester_id
    ):
        return render(
            request,
            'academics/access_denied.html',
            status=403
        )

    pyqs = subject.pyqs.filter(
        is_active=True
    )

    context = {
        'subject': subject,
        'pyqs': pyqs,
    }

    return render(
        request,
        'academics/subject_pyqs.html',
        context
    )


# =========================================
# SUBJECT ASSIGNMENTS
# =========================================

@login_required
def subject_assignments(request, subject_id):

    subject = get_object_or_404(
        Subject,
        id=subject_id,
        is_active=True
    )

    # Student sirf apne semester ka subject access kar sake
    if (
        request.user.role == 'student'
        and request.user.semester_id != subject.semester_id
    ):
        return render(
            request,
            'academics/access_denied.html',
            status=403
        )

    # Subject ke active assignments
    assignments = subject.assignments.filter(
        is_active=True
    )

    # Current student ne kaun se assignments submit kiye hain
    submitted_assignment_ids = AssignmentSubmission.objects.filter(
        student=request.user,
        assignment__subject=subject
    ).values_list(
        'assignment_id',
        flat=True
    )

    context = {
        'subject': subject,
        'assignments': assignments,
        'submitted_assignment_ids': submitted_assignment_ids,
    }

    return render(
        request,
        'academics/subject_assignments.html',
        context
    )


# =========================================
# SUBMIT / RESUBMIT ASSIGNMENT
# =========================================

@login_required
def submit_assignment(request, assignment_id):

    assignment = get_object_or_404(
        Assignment,
        id=assignment_id,
        is_active=True
    )

    # Sirf student assignment submit kar sakta hai
    if request.user.role != 'student':
        return redirect('home')

    # Student sirf apne semester ka assignment submit kar sake
    if (
        request.user.semester_id
        != assignment.subject.semester_id
    ):
        return render(
            request,
            'academics/access_denied.html',
            status=403
        )

    # Existing submission check
    submission = AssignmentSubmission.objects.filter(
        assignment=assignment,
        student=request.user
    ).first()

    # Form submit hua
    if request.method == 'POST':

        form = AssignmentSubmissionForm(
            request.POST,
            request.FILES,
            instance=submission
        )

        if form.is_valid():

            new_submission = form.save(
                commit=False
            )

            new_submission.assignment = assignment
            new_submission.student = request.user

            new_submission.save()

            return redirect(
                'academics:subject_assignments',
                subject_id=assignment.subject.id
            )

    else:

        form = AssignmentSubmissionForm(
            instance=submission
        )

    context = {
        'assignment': assignment,
        'form': form,
        'submission': submission,
    }

    return render(
        request,
        'academics/submit_assignment.html',
        context
    )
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

            review = form.save(
                commit=False
            )

            if review.is_reviewed:
                review.reviewed_at = timezone.now()

            review.save()

            return redirect("dashboard")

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




@login_required
def mark_attendance(request):
    if request.user.role != "teacher":
        return redirect("home")

    from datetime import date
    from django.contrib import messages
    from django.db import transaction

    today = timezone.localdate()
    subjects = Subject.objects.filter(is_active=True)

    # Teacher ko sirf assigned subject dikhayein,
    # agar teacher ka subject assigned hai.
    if request.user.subject_id:
        subjects = subjects.filter(id=request.user.subject_id)

    selected_subject_id = (
        request.POST.get("subject")
        if request.method == "POST"
        else request.GET.get("subject")
    )

    selected_date = (
        request.POST.get("date")
        if request.method == "POST"
        else request.GET.get("date")
    ) or today.isoformat()

    # Date validate karein
    try:
        attendance_date = date.fromisoformat(selected_date)
    except (ValueError, TypeError):
        attendance_date = today
        selected_date = today.isoformat()

        if request.method == "POST":
            messages.error(request, "Please select a valid date.")
            return redirect("academics:mark_attendance")

    selected_subject = None
    students = []
    attendance_records = {}

    # Subject aur semester ke students load karein
    if selected_subject_id:
        selected_subject = get_object_or_404(
            subjects,
            id=selected_subject_id
        )

        students = list(
            selected_subject.semester.students.filter(
                role="student"
            ).order_by("username")
        )

    # Bulk attendance save/update
    if request.method == "POST":
        if not selected_subject:
            messages.error(request, "Please select a valid subject.")
            return redirect("academics:mark_attendance")

        if not students:
            messages.error(
                request,
                "No students found for this subject's semester."
            )
            return redirect(
                f"{request.path}?subject={selected_subject.id}"
                f"&date={selected_date}"
            )

        # Sabhi students ka status validate karein
        submitted_statuses = {}

        for student in students:
            status = request.POST.get(
                f"attendance_{student.id}"
            )

            if status not in ("present", "absent"):
                messages.error(
                    request,
                    f"Please mark attendance for {student.username}."
                )
                return redirect(
                    f"{request.path}?subject={selected_subject.id}"
                    f"&date={selected_date}"
                )

            submitted_statuses[student.id] = status

        # Saare records ek transaction mein save honge
        with transaction.atomic():
            for student in students:
                status = submitted_statuses[student.id]

                Attendance.objects.update_or_create(
                    student=student,
                    subject=selected_subject,
                    date=attendance_date,
                    defaults={
                        "is_present": status == "present"
                    },
                )

        messages.success(
            request,
            "Class attendance saved successfully!"
        )

        return redirect(
            f"{request.path}?subject={selected_subject.id}"
            f"&date={selected_date}"
        )

    # Pehle se saved attendance load karein
    if selected_subject:
        attendance_records = {
            record.student_id: record.is_present
            for record in Attendance.objects.filter(
                subject=selected_subject,
                date=attendance_date,
                student__in=students,
            )
        }

    # Template ke liye student aur status ek saath
    student_rows = [
        {
            "student": student,
            "status": attendance_records.get(student.id),
        }
        for student in students
    ]

    return render(
        request,
        "academics/mark_attendance.html",
        {
            "subjects": subjects,
            "selected_subject": selected_subject,
            "selected_date": selected_date,
            "students": students,
            "student_rows": student_rows,
            "attendance_records": attendance_records,
        },
    )

@login_required

def attendance_history(request):

    records = Attendance.objects.filter(
        student=request.user
    ).select_related(
        'subject'
    ).order_by(
        '-date'
    )

    # =========================================
    # OVERALL ATTENDANCE
    # =========================================

    total_classes = records.count()

    present_classes = records.filter(
        is_present=True
    ).count()

    absent_classes = records.filter(
        is_present=False
    ).count()

    if total_classes > 0:
        overall_percentage = round(
            (present_classes / total_classes) * 100,
            1
        )
    else:
        overall_percentage = 0


    # =========================================
    # SUBJECT-WISE ATTENDANCE
    # =========================================

    subjects = request.user.semester.subjects.filter(
        is_active=True
    )

    attendance_data = []

    for subject in subjects:

        subject_records = records.filter(
            subject=subject
        )

        subject_total = subject_records.count()

        subject_present = subject_records.filter(
            is_present=True
        ).count()

        subject_absent = subject_records.filter(
            is_present=False
        ).count()

        if subject_total > 0:

            percentage = round(
                (subject_present / subject_total) * 100,
                1
            )

        else:

            percentage = 0


        attendance_data.append({
            'subject': subject,
            'total': subject_total,
            'present': subject_present,
            'absent': subject_absent,
            'percentage': percentage,
        })


    context = {
        'records': records,

        'total_classes': total_classes,
        'present_classes': present_classes,
        'absent_classes': absent_classes,
        'overall_percentage': overall_percentage,

        'attendance_data': attendance_data,
    }

    return render(
        request,
        'academics/attendance_history.html',
        context
    )
@login_required
def upload_note(request):
    if request.user.role!="teacher":
        return redirect("home")
    if request.method=="POST":

        form=NoteForm(request.POST,request.FILES)
        if form.is_valid():
            form.save()
            return redirect("accounts:dashboard")
    else:
        form=NoteForm()
    return render(request,"academics/upload_note.html",{"form":form})  
# ////


@login_required
def upload_pyq(request):

    if request.user.role != "teacher":
        return redirect("home")

    if request.method == "POST":
        form = PYQForm(request.POST, request.FILES)

        if form.is_valid():
            form.save()
            return redirect("accounts:dashboard")

    else:
        form = PYQForm()

    return render(
        request,
        "academics/upload_pyq.html",
        {"form": form}
    )  
@login_required
def manage_pyqs(request):

    if request.user.role != "teacher":
        return redirect("home")

    pyqs = PreviousYearPaper.objects.filter(
        is_active=True
    ).select_related(
        "subject"
    )

    return render(
        request,
        "academics/manage_pyqs.html",
        {
            "pyqs": pyqs
        }
    )


@login_required
def delete_pyq(request, pyq_id):

    if request.user.role != "teacher":
        return redirect("home")

    pyq = get_object_or_404(
        PreviousYearPaper,
        id=pyq_id
    )

    pyq.delete()

    return redirect("academics:manage_pyqs")
@login_required
def edit_pyq(request, pyq_id):

    if request.user.role != "teacher":
        return redirect("home")

    pyq = get_object_or_404(
        PreviousYearPaper,
        id=pyq_id
    )

    if request.method == "POST":

        form = PYQForm(
            request.POST,
            request.FILES,
            instance=pyq
        )

        if form.is_valid():
            form.save()

            return redirect(
                "academics:manage_pyqs"
            )

    else:

        form = PYQForm(
            instance=pyq
        )

    return render(
        request,
        "academics/edit_pyq.html",
        {
            "form": form,
            "pyq": pyq
        }
    )