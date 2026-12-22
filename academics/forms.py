from django import forms
from .models import AssignmentSubmission
from .models import Attendance
from .models import Note
from .models import PreviousYearPaper


class AssignmentSubmissionForm(forms.ModelForm):

    class Meta:
        model = AssignmentSubmission

        fields = [
            'file',
        ]

        widgets = {
            'file': forms.ClearableFileInput(
                attrs={
                    'class': 'submission-file-input',
                    'accept': '.pdf,.doc,.docx'
                }
            )
        }
class ReviewSubmissionForm(forms.ModelForm):

    class Meta:

        model = AssignmentSubmission

        fields = [
            "marks",
            "feedback",
            "is_reviewed",
        ]

        widgets = {

            "marks": forms.NumberInput(
                attrs={
                    "class": "form-control"
                }
            ),

            "feedback": forms.Textarea(
                attrs={
                    "rows":5,
                    "class":"form-control"
                }
            ),

            "is_reviewed": forms.CheckboxInput()

        }    
class AttendanceForm(forms.ModelForm):

    class Meta:
        model = Attendance
        fields = [
            'student',
            'subject',
            'date',
            'is_present',
        ]

        widgets = {
            'date': forms.DateInput(
                attrs={
                    'type': 'date'
                }
            )
        }


class NoteForm(forms.ModelForm):

    class Meta:
        model = Note
        fields = [
            'subject',
            'title',
            'description',
            'file',
        ]  
from .models import PreviousYearPaper

class PYQForm(forms.ModelForm):

    class Meta:
        model = PreviousYearPaper
        fields = [
            'subject',
            'title',
            'year',
            'exam_type',
            'file'
        ]

        widgets = {
            'subject': forms.Select(attrs={
                'class': 'form-control'
            }),

            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter title'
            }),

            'year': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '2025'
            }),

            'exam_type': forms.Select(attrs={
                'class': 'form-control'
            }),
        }