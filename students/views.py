import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Count, Avg
from students.models import Student, Subject, Result, Attendance
from students.forms import StudentForm, SubjectForm, ResultForm, AttendanceForm


# ─────────────────────────────────────
# DASHBOARD
# ─────────────────────────────────────
@login_required
def dashboard(request):
    total_students  = Student.objects.count()
    passed_students = Student.objects.filter(passed=True).count()
    failed_students = Student.objects.filter(passed=False).count()
    active_students = Student.objects.filter(is_active=True).count()

    avg_data  = Student.objects.aggregate(avg=Avg('marks'))
    avg_marks = round(avg_data['avg'] or 0, 1)

    std_wise = list(
        Student.objects.values('standard')
        .annotate(total=Count('id'))
        .order_by('standard')
    )

    marks_dist = {
        '0-40':   Student.objects.filter(marks__lt=40).count(),
        '40-50':  Student.objects.filter(marks__gte=40, marks__lt=50).count(),
        '50-60':  Student.objects.filter(marks__gte=50, marks__lt=60).count(),
        '60-75':  Student.objects.filter(marks__gte=60, marks__lt=75).count(),
        '75-90':  Student.objects.filter(marks__gte=75, marks__lt=90).count(),
        '90-100': Student.objects.filter(marks__gte=90).count(),
    }

    grade_dist = {
        'A+': Student.objects.filter(marks__gte=90).count(),
        'A':  Student.objects.filter(marks__gte=75, marks__lt=90).count(),
        'B':  Student.objects.filter(marks__gte=60, marks__lt=75).count(),
        'C':  Student.objects.filter(marks__gte=50, marks__lt=60).count(),
        'F':  Student.objects.filter(marks__lt=50).count(),
    }

    section_wise = list(
        Student.objects.values('section')
        .annotate(total=Count('id'))
        .order_by('section')
    )

    recent_students = Student.objects.order_by('-admitted_on', '-id')[:5]
    top_students    = Student.objects.filter(is_active=True).order_by('-marks')[:5]

    context = {
        'total_students':  total_students,
        'passed_students': passed_students,
        'failed_students': failed_students,
        'active_students': active_students,
        'avg_marks':       avg_marks,
        'std_wise':        std_wise,
        'marks_dist':      marks_dist,
        'grade_dist':      grade_dist,
        'section_wise':    section_wise,
        'recent_students': recent_students,
        'top_students':    top_students,
        'std_labels':      [row['standard'] for row in std_wise],
        'std_values':      [row['total']    for row in std_wise],
        'grade_labels':    list(grade_dist.keys()),
        'grade_values':    list(grade_dist.values()),
        'marks_labels':    list(marks_dist.keys()),
        'marks_values':    list(marks_dist.values()),
    }
    return render(request, 'dashboard.html', context)


# ─────────────────────────────────────
# ADD STUDENT
# ─────────────────────────────────────
@login_required
def add_student(request):
    if request.method == 'POST':
        fm = StudentForm(request.POST, request.FILES)
        if fm.is_valid():
            student = fm.save()
            messages.success(request, f'Student {student.name} added successfully!')
            return redirect('student_list')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        fm = StudentForm()
    return render(request, 'add_student.html', {'form': fm})


# ─────────────────────────────────────
# STUDENT LIST
# ─────────────────────────────────────
@login_required
def student_list(request):
    students = Student.objects.filter(is_active=True)

    search   = request.GET.get('search', '')
    standard = request.GET.get('standard', '')
    section  = request.GET.get('section', '')
    status   = request.GET.get('status', '')

    if search:
        students = students.filter(
            Q(name__icontains=search) |
            Q(email__icontains=search) |
            Q(phone__icontains=search)
        )
    if standard:
        students = students.filter(standard=standard)
    if section:
        students = students.filter(section__iexact=section)
    if status == 'passed':
        students = students.filter(passed=True)
    elif status == 'failed':
        students = students.filter(passed=False)

    students = students.order_by('standard', 'name')

    # Stats BEFORE pagination
    total_count  = students.count()
    passed_count = students.filter(passed=True).count()
    failed_count = students.filter(passed=False).count()
    avg_data     = students.aggregate(avg=Avg('marks'))
    stats = {
        'total':  total_count,
        'passed': passed_count,
        'failed': failed_count,
        'avg':    avg_data['avg'] or 0,
    }

    paginator   = Paginator(students, 10)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    context = {
        'students':  page_obj,
        'page_obj':  page_obj,
        'search':    search,
        'standard':  standard,
        'section':   section,
        'status':    status,
        'stats':     stats,
        'standards': ['6', '7', '8', '9', '10'],
    }
    return render(request, 'student_list.html', context)


# ─────────────────────────────────────
# EDIT STUDENT
# ─────────────────────────────────────
@login_required
def edit_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        fm = StudentForm(request.POST, request.FILES, instance=student)
        if fm.is_valid():
            fm.save()
            messages.success(request, f'{student.name} updated successfully!')
            return redirect('student_detail', pk=student.pk)
            # ← Fixed: redirect to detail page, not list
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        fm = StudentForm(instance=student)
    return render(request, 'edit_student.html', {'form': fm, 'student': student})


# ─────────────────────────────────────
# DELETE STUDENT
# ─────────────────────────────────────
@login_required
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        name = student.name
        student.delete()
        messages.success(request, f'Student {name} deleted successfully!')
        return redirect('student_list')
    return render(request, 'delete_student.html', {'student': student})


# ─────────────────────────────────────
# STUDENT DETAIL — BUG FIXED HERE
# ─────────────────────────────────────
@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    results = student.results.all().select_related('subject')

    # ✅ CORRECT ORDER: get full queryset first, filter, THEN slice
    all_attendance = student.attendance.all().order_by('-date')

    # All counting/filtering on the FULL queryset — no slice yet
    total_days   = all_attendance.count()
    present_days = all_attendance.filter(status='P').count()
    absent_days  = all_attendance.filter(status='A').count()
    late_days    = all_attendance.filter(status='L').count()

    # Slice LAST — only for display in template
    attendance = all_attendance[:30]

    attendance_pct = round((present_days / total_days * 100), 1) if total_days > 0 else 0

    context = {
        'student':        student,
        'results':        results,
        'attendance':     attendance,
        'total_days':     total_days,
        'present_days':   present_days,
        'absent_days':    absent_days,
        'late_days':      late_days,
        'attendance_pct': attendance_pct,
    }
    return render(request, 'student_detail.html', context)


# ─────────────────────────────────────
# ADD RESULT
# ─────────────────────────────────────
@login_required
def add_result(request, pk):
    student = get_object_or_404(Student, pk=pk)
    if request.method == 'POST':
        fm = ResultForm(request.POST)
        if fm.is_valid():
            result = fm.save(commit=False)
            result.student = student
            result.save()
            messages.success(request, f'Result added for {student.name}!')
            return redirect('student_detail', pk=student.pk)
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        fm = ResultForm(initial={'student': student})
    return render(request, 'add_result.html', {'form': fm, 'student': student})


# ─────────────────────────────────────
# RESULTS LIST
# ─────────────────────────────────────
@login_required
def results_list(request):
    results  = Result.objects.select_related('student', 'subject').all()
    search   = request.GET.get('search', '').strip()
    standard = request.GET.get('standard', '').strip()

    if search:
        results = results.filter(
            Q(student__name__icontains=search) |
            Q(subject__name__icontains=search)
        )
    if standard:
        results = results.filter(student__standard=standard)

    results = results.order_by('-exam_date')

    total_results = results.count()  # count before pagination

    paginator   = Paginator(results, 15)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    context = {
        'results':       page_obj,
        'page_obj':      page_obj,
        'search':        search,
        'standard':      standard,
        'standards':     ['6', '7', '8', '9', '10'],
        'total_results': total_results,
    }
    return render(request, 'results_list.html', context)


# ─────────────────────────────────────
# DELETE RESULT
# ─────────────────────────────────────
@login_required
def delete_result(request, pk):
    result     = get_object_or_404(Result, pk=pk)
    student_pk = result.student.pk
    result.delete()
    messages.success(request, 'Result deleted.')
    return redirect('student_detail', pk=student_pk)


# ─────────────────────────────────────
# MARK ATTENDANCE
# ─────────────────────────────────────
@login_required
def mark_attendance(request):
    students = Student.objects.filter(is_active=True).order_by('standard', 'name')

    if request.method == 'POST':
        from datetime import datetime
        att_date_str = request.POST.get('att_date')
        if not att_date_str:
            messages.error(request, 'Please select a date.')
            return redirect('mark_attendance')

        att_date    = datetime.strptime(att_date_str, '%Y-%m-%d').date()
        saved_count = 0

        for student in students:
            status = request.POST.get(f'status_{student.pk}', 'A')
            Attendance.objects.update_or_create(
                student=student,
                date=att_date,
                defaults={'status': status}
            )
            saved_count += 1

        messages.success(request, f'Attendance marked for {saved_count} students on {att_date}.')
        return redirect('attendance_list')

    from datetime import date as date_obj
    return render(request, 'mark_attendance.html', {
        'students': students,
        'today':    date_obj.today(),
    })


# ─────────────────────────────────────
# ATTENDANCE LIST
# ─────────────────────────────────────
@login_required
def attendance_list(request):
    from datetime import date as date_obj

    att_date   = request.GET.get('date', '')
    search     = request.GET.get('search', '')
    attendance = Attendance.objects.select_related('student').all()

    if att_date:
        attendance = attendance.filter(date=att_date)
    if search:
        attendance = attendance.filter(student__name__icontains=search)

    attendance = attendance.order_by('-date', 'student__name')

    summary = None
    if att_date:
        summary = {
            'total':   attendance.count(),
            'present': attendance.filter(status='P').count(),
            'absent':  attendance.filter(status='A').count(),
            'late':    attendance.filter(status='L').count(),
        }

    paginator   = Paginator(attendance, 20)
    page_number = request.GET.get('page', 1)
    page_obj    = paginator.get_page(page_number)

    context = {
        'attendance': page_obj,
        'page_obj':   page_obj,
        'att_date':   att_date,
        'search':     search,
        'summary':    summary,
        'today':      date_obj.today(),
    }
    return render(request, 'attendance_list.html', context)