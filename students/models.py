from django.db import models

# Create your models here.
class TimeStamp(models.Model):
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    
    class Meta:
        abstract=True
        
class Student(TimeStamp):
    name=models.CharField(max_length=100)
    email=models.EmailField(max_length=100, unique=True)
    phone=models.CharField(max_length=15, null=True, blank=True)
    dob=models.DateTimeField(blank=True, null=True, verbose_name='Date of birth')
    photo=models.ImageField(upload_to='student_photos/', null=True, blank=True)
    STANDARD_CHOICES=[
        ('6','Standard 6'),
        ('7','Standard 7'),
        ('8','Standard 8'),
        ('9','Standard 9'),
        ('10','Standard 10')
    ]
    standard=models.CharField(max_length=5, choices=STANDARD_CHOICES, default='10')
    section=models.CharField(max_length=5, default='A')
    marks=models.IntegerField(default=0)
    passed=models.BooleanField(default=False)
    is_active=models.BooleanField(default=True)
    admitted_on=models.DateField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} | Std{self.standard}-{self.section}"
    
    def grade(self):
        if self.marks>=90: return 'A+'
        if self.marks>=75: return 'A'
        if self.marks>=60: return 'B'
        if self.marks>=50: return 'C'
        return 'F'
    
    def save(self,*args, **kwargs):
        self.passed = self.marks >= 50
        super().save(*args, **kwargs)
        
    class Meta:
        ordering=['standard', 'name']
        verbose_name_plural='Students'
        
    # subject
class Subject(TimeStamp):
    name=models.CharField(max_length=100)
    standard=models.CharField(max_length=5)
    def __str__(self):
        return f"{self.name}|{self.standard}"
    class Meta:
        ordering=['standard','name']

class Result(TimeStamp):
    student=models.ForeignKey(Student, on_delete=models.CASCADE, related_name='results')
    subject=models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='results')
    # ForeignKey → one student can have many results
    # on_delete=CASCADE → if student deleted, results deleted too
    # related_name → student.results.all() gives all results
    marks_obtained =models.IntegerField(default=0)
    max_marks      =models.IntegerField(default=100)
    exam_date      =models.DateField()
    def percentage(self):
        return round((self.marks_obtained/self.max_marks)*100,2)
    def __str__(self):
        return f"{self.student.name} | {self.subject.name} | {self.marks_obtained}"
    class Meta:
        ordering  = ['-exam_date']
        unique_together = ['student', 'subject', 'exam_date']
        # unique_together → one student cannot have two entries
        # for same subject on same date
        
# Attendance
class Attendance(TimeStamp):
    student=models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendance')
    date=models.DateField()
    STATUS_CHOICES=[
        ('P','Present'),
        ('A', 'Absent'),
        ('L', 'Late'),
    ]
    status=models.CharField(max_length=1,choices=STATUS_CHOICES, default='P')
    def __str__(self):
        return f"{self.student.name} | {self.date} | {self.status}"
    class Meta:
        ordering        = ['-date']
        unique_together = ['student', 'date']
        # one attendance record per student per day    

        