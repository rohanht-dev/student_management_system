from django import forms
from students.models import Student, Subject, Result, Attendance


# ════════════════════════════════════════════════════
# FORM 1 — Student Form (ModelForm)
# Used for: Add New Student + Edit Existing Student
# ModelForm auto-creates fields from Student model
# fm.save() saves to MySQL in one line
# ════════════════════════════════════════════════════
class StudentForm(forms.ModelForm):

    class Meta:
        model  = Student
        fields = [
            'name', 'email', 'phone', 'dob',
            'standard', 'section', 'marks', 'photo', 'is_active'
        ]
        # We list only the fields we want in the form
        # 'passed' is excluded — it is auto-calculated in model's save()
        # 'admitted_on' excluded — auto_now_add handles it
        # 'created_at', 'updated_at' excluded — from TimeStamp mixin

        widgets = {
            # TextInput — single line text box
            'name': forms.TextInput(attrs={
                'placeholder': 'Enter full name',
                'class':       'form-control',
            }),
            'email': forms.EmailInput(attrs={
                'placeholder': 'Enter email address',
                'class':       'form-control',
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': 'Enter 10-digit phone number',
                'class':       'form-control',
            }),
            # DateInput — shows date picker
            'dob': forms.DateInput(attrs={
                'type':  'date',
                'class': 'form-control',
            }),
            # Select — dropdown (standard choices already defined in model)
            'standard': forms.Select(attrs={
                'class': 'form-control',
            }),
            'section': forms.TextInput(attrs={
                'placeholder': 'e.g. A or B',
                'class':       'form-control',
            }),
            'marks': forms.NumberInput(attrs={
                'placeholder': 'Enter total marks (0-100)',
                'class':       'form-control',
                'min':         '0',
                'max':         '100',
            }),
            # ClearableFileInput — file picker button (default for ImageField)
            'photo': forms.ClearableFileInput(attrs={
                'class':  'form-control',
                'accept': 'image/*',
                # accept='image/*' → browser shows only image files
            }),
        }

        labels = {
            'name':      'Student Full Name',
            'email':     'Email Address',
            'phone':     'Phone Number',
            'dob':       'Date of Birth',
            'standard':  'Class / Standard',
            'section':   'Section',
            'marks':     'Total Marks (out of 100)',
            'photo':     'Student Photo',
            'is_active': 'Currently Active Student',
        }

        error_messages = {
            'name':  {'required': 'Please enter student name'},
            'email': {'required': 'Email is required',
                      'unique':   'This email is already registered'},
            'marks': {'required': 'Please enter marks'},
        }

    def clean_phone(self):
        # Custom validation for phone number
        phone = self.cleaned_data.get('phone')
        if phone:
            # Only validate if phone is provided (it's optional)
            if not phone.isdigit():
                raise forms.ValidationError('Phone must contain only digits')
            if len(phone) != 10:
                raise forms.ValidationError('Phone must be exactly 10 digits')
        return phone

    def clean_marks(self):
        marks = self.cleaned_data.get('marks')
        if marks is not None:
            if marks < 0 or marks > 100:
                raise forms.ValidationError('Marks must be between 0 and 100')
        return marks


# ════════════════════════════════════════════════════
# FORM 2 — Subject Form
# ════════════════════════════════════════════════════
class SubjectForm(forms.ModelForm):
    class Meta:
        model  = Subject
        fields = ['name', 'standard']
        widgets = {
            'name':     forms.TextInput(attrs={'placeholder': 'Subject name', 'class': 'form-control'}),
            'standard': forms.TextInput(attrs={'placeholder': 'e.g. 10', 'class': 'form-control'}),
        }


# ════════════════════════════════════════════════════
# FORM 3 — Result Form
# ════════════════════════════════════════════════════
class ResultForm(forms.ModelForm):
    class Meta:
        model  = Result
        fields = ['student', 'subject', 'marks_obtained', 'max_marks', 'exam_date']
        widgets = {
            'student':        forms.HiddenInput(),
            # HiddenInput → student is set by URL pk, not shown in form
            'subject':        forms.Select(attrs={'class': 'form-control'}),
            'marks_obtained': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0', 'placeholder': 'Marks obtained'
            }),
            'max_marks': forms.NumberInput(attrs={
                'class': 'form-control', 'min': '0', 'value': '100'
            }),
            'exam_date': forms.DateInput(attrs={
                'type': 'date', 'class': 'form-control'
            }),
        }


# ════════════════════════════════════════════════════
# FORM 4 — Attendance Form
# ════════════════════════════════════════════════════
class AttendanceForm(forms.ModelForm):
    class Meta:
        model  = Attendance
        fields = ['student', 'date', 'status']
        widgets = {
            'student': forms.Select(attrs={'class': 'form-control'}),
            'date':    forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'status':  forms.Select(attrs={'class': 'form-control'}),
        }