from django import forms

from students.models import Student


class StudentFilterForm(forms.Form):
    department = forms.ChoiceField(
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    gender = forms.ChoiceField(
        required=False,
        choices=[('', 'All genders'), *Student.GENDER_CHOICES],
        widget=forms.Select(attrs={'class': 'form-select'}),
    )
    min_marks = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=100,
        max_digits=5,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
    )
    max_marks = forms.DecimalField(
        required=False,
        min_value=0,
        max_value=100,
        max_digits=5,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
    )

    def __init__(self, *args, departments=(), **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].choices = [
            ('', 'All departments'),
            *((department, department) for department in departments),
        ]

    def clean(self):
        cleaned_data = super().clean()
        min_marks = cleaned_data.get('min_marks')
        max_marks = cleaned_data.get('max_marks')

        if min_marks is not None and max_marks is not None and min_marks > max_marks:
            self.add_error('max_marks', 'Maximum marks must be at least minimum marks.')

        return cleaned_data


class StudentForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = [
            'roll_number',
            'student_name',
            'age',
            'gender',
            'department',
            'email',
            'phone',
            'marks',
        ]
        labels = {
            'roll_number': 'Roll Number',
            'student_name': 'Student Name',
            'age': 'Age',
            'gender': 'Gender',
            'department': 'Department',
            'email': 'Email',
            'phone': 'Phone',
            'marks': 'Marks',
        }
        widgets = {
            'roll_number': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter roll number',
            }),
            'student_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter student name',
            }),
            'age': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter age',
            }),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'department': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter department',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email address',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter phone number',
            }),
            'marks': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter marks (0-100)',
                'step': '0.01',
            }),
        }