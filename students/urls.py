from django.urls import path
from students import views

urlpatterns = [
    # ── Core ──
    path('',                          views.dashboard,      name='dashboard'),
    path('add-student/',              views.add_student,    name='add_student'),
    path('students/',                 views.student_list,   name='student_list'),

    # ── Student CRUD ──
    path('students/<int:pk>/',        views.student_detail, name='student_detail'),
    path('students/<int:pk>/edit/',   views.edit_student,   name='edit_student'),
    path('students/<int:pk>/delete/', views.delete_student, name='delete_student'),

    # ── Results ──
    path('results/',                         views.results_list,  name='results_list'),
    path('students/<int:pk>/add-result/',    views.add_result,    name='add_result'),
    path('results/<int:pk>/delete/',         views.delete_result, name='delete_result'),

    # ── Attendance ──
    path('attendance/',       views.attendance_list,  name='attendance_list'),
    path('attendance/mark/',  views.mark_attendance,  name='mark_attendance'),
]