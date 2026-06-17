from django.contrib import admin

# Register your models here.
from students.models import Student, Subject, Result, Attendance

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display=('id','name','email', 'standard', 'section', 'marks', 'passed', 'is_active')
    list_filter=('standard', 'section', 'passed', 'is_active')
    search_fields=('name', 'email', 'phone')
    # search_fields → search box in admin works on these fields
    ordering=('standard', 'name')
    
@admin.register
class SubjectAdmin(admin.ModelAdmin):
    list_display=('id', 'name', 'standard')
    list_filter=('standard',)
    
@admin.register
class ResultAdmin(admin.ModelAdmin):
    list_display=('student', 'subject', 'marks_obtained','max_marks', 'exam_date')
    list_filter=('subject', 'exam_date')

@admin.register
class AttendanceAdmin(admin.ModelAdmin):
    list_display=('student', 'date', 'status')
    list_filter=('status', 'date')
    
