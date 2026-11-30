from urllib.parse import urlencode
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.contrib import messages
from django.views.generic import FormView
from django.urls import reverse_lazy, reverse

from .forms import RegisterForm, VerifyForm, ProfileForm, LessonForm
from .models import CustomUser, Lesson, Attendance
from .service import UserService


class RegisterView(FormView):
    form_class = RegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('verify')

    def form_valid(self, form):
        created = UserService.create_user(
            username=form.cleaned_data['username'],
            email=form.cleaned_data['email'],
            password=form.cleaned_data['password1'],
        )
        if not created:
            messages.error(self.request, 'Error creating user')
            return self.form_invalid(form)
        messages.success(self.request, 'User Created Successfully')
        return redirect(self.success_url)


class VerifyView(FormView):
    form_class = VerifyForm
    template_name = 'users/verify.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        verified = UserService.verify_otp(form.cleaned_data['otp'])
        if not verified:
            messages.error(self.request, 'Invalid or expired OTP')
            return self.form_invalid(form)
        messages.success(self.request, 'Account verified')
        return super().form_valid(form)


@login_required
def profile_view(request):
    user = request.user
    context = {}

    if user.role == 'student':
        attended = Attendance.objects.filter(
            student=user, is_present=True
        ).select_related('lesson', 'lesson__teacher').order_by('-lesson__created_at')
        context['attended_lessons'] = attended
        context['attended_count'] = attended.count()
    else:
        lessons = Lesson.objects.filter(teacher=user).order_by('-created_at')
        context['lessons_count'] = lessons.count()
        context['recent_lessons'] = lessons[:5]

    return render(request, 'users/profile.html', context)


@login_required
def edit_profile_view(request):
    user = request.user
    profile_form = ProfileForm(instance=user)

    if request.method == 'POST':
        ok, profile_form = UserService.update_profile(user, request.POST, request.FILES)
        if ok:
            messages.success(self.request, 'Profile updated successfully')
            return redirect('profile')

    return render(request, 'users/edit_profile.html', {
        'profile_form': profile_form,
    })


@login_required
def lessons_view(request):
    lessons = Lesson.objects.select_related('teacher').order_by('-created_at')
    return render(request, 'users/lessons.html', {'lessons': lessons})


@login_required
def teacher_dashboard_view(request):
    if request.user.role != 'teacher':
        return HttpResponseForbidden()

    lesson_form = LessonForm()
    if request.method == 'POST' and 'create_lesson' in request.POST:
        lesson_form = LessonForm(request.POST)
        if lesson_form.is_valid():
            UserService.create_lesson(
                teacher=request.user,
                title=lesson_form.cleaned_data['title'],
                description=lesson_form.cleaned_data['description'],
            )
            messages.success(request, 'Lesson created')
            return redirect('teacher_dashboard')

    lessons = Lesson.objects.filter(teacher=request.user).order_by('-created_at')
    return render(request, 'users/teacher.html', {
        'lesson_form': lesson_form,
        'lessons': lessons,
    })


@login_required
def attendance_view(request, lesson_id):
    if request.user.role != 'teacher':
        return HttpResponseForbidden()

    lesson = get_object_or_404(Lesson, id=lesson_id, teacher=request.user)
    course_filter = request.GET.get('course', '').strip()

    all_students = list(CustomUser.objects.filter(role='student').order_by('username'))
    if course_filter in ('2', '3', '4'):
        target_course = int(course_filter)
        students = [s for s in all_students if s.course == target_course]
    else:
        course_filter = ''
        students = all_students

    if request.method == 'POST':
        present_ids_set = set(request.POST.getlist('present_students'))
        for student in students:
            Attendance.objects.update_or_create(
                lesson=lesson,
                student=student,
                defaults={'is_present': str(student.id) in present_ids_set},
            )
        messages.success(request, 'Attendance saved')
        base_url = reverse('attendance', args=[lesson.id])
        if course_filter:
            return redirect(f"{base_url}?{urlencode({'course': course_filter})}")
        return redirect(base_url)

    present_ids = list(
        Attendance.objects.filter(
            lesson=lesson,
            student_id__in=[s.id for s in students],
            is_present=True,
        ).values_list('student_id', flat=True)
    )

    return render(request, 'users/attendance.html', {
        'lesson': lesson,
        'students': students,
        'present_ids': present_ids,
        'course_filter': course_filter,
    })