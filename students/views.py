from django.contrib import messages
from django.db.models import Avg, Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from students.forms import StudentFilterForm, StudentForm
from students.models import Student


def student_list(request):
    query = request.GET.get('q', '').strip()
    departments = list(
        Student.objects.order_by('department')
        .values_list('department', flat=True)
        .distinct()
    )
    filter_form = StudentFilterForm(
        request.GET or None,
        departments=departments,
    )
    students = Student.objects.all()

    if query:
        students = students.filter(
            Q(student_name__icontains=query) | Q(roll_number__icontains=query)
        )

    if filter_form.is_valid():
        filters = filter_form.cleaned_data
        if filters['department']:
            students = students.filter(department=filters['department'])
        if filters['gender']:
            students = students.filter(gender=filters['gender'])
        if filters['min_marks'] is not None:
            students = students.filter(marks__gte=filters['min_marks'])
        if filters['max_marks'] is not None:
            students = students.filter(marks__lte=filters['max_marks'])

    student_stats = Student.objects.aggregate(
        total=Count('pk'),
        average_marks=Avg('marks'),
    )
    is_filtered = bool(
        query
        or any(
            request.GET.get(key, '').strip()
            for key in ('department', 'gender', 'min_marks', 'max_marks')
        )
    )

    return render(
        request,
        'student_list.html',
        {
            'students': students.order_by('student_name', 'roll_number'),
            'total_students': student_stats['total'],
            'average_marks': student_stats['average_marks'],
            'department_count': len(departments),
            'matching_students': students.count(),
            'filter_form': filter_form,
            'is_filtered': is_filtered,
            'q': query,
        },
    )


def add_student(request):
    if request.method == 'POST':
        form = StudentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student added successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm()

    return render(request, 'add_student.html', {'form': form})


def edit_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        form = StudentForm(request.POST, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, 'Student updated successfully.')
            return redirect('student_list')
        messages.error(request, 'Please correct the errors below.')
    else:
        form = StudentForm(instance=student)

    return render(
        request,
        'edit_student.html',
        {'form': form, 'student': student},
    )


def delete_student(request, student_id):
    student = get_object_or_404(Student, pk=student_id)

    if request.method == 'POST':
        student.delete()
        messages.success(request, 'Student deleted successfully.')
        return redirect('student_list')

    return render(
        request,
        'students/student_confirm_delete.html',
        {'student': student},
    )
