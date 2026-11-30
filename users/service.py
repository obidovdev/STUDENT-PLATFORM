from django.core.mail import send_mail
from django.db import transaction, IntegrityError
from .models import CustomUser, UserOTP, Lesson, Attendance
from random import randint
from .tasks import send_otp_email
from datetime import timedelta
from django.utils import timezone


class UserService:
    @staticmethod
    def generate_otp():
        return str(randint(100000, 999999))

    @staticmethod
    def send_otp_email(username: str, email: str, otp: str):
        send_mail(
            subject="OTP sent by obidovdev",
            message=f"Hello {username} Your OTP is {otp}",
            html_message=f"<p>Hello Dear <strong> {username} </strong> OTP sent by obidovdev Your OTP is <strong>{otp}</strong> </p>",
            from_email="obidovdeveloper@gmail.com",
            recipient_list=[email],
        )

    @staticmethod
    @transaction.atomic
    def create_user(username, email, password):
        try:
            user = CustomUser.objects.create_user(
                username=username,
                email=email,
                password=password,
                role='student',
                is_active=False,
            )
            otp = UserService.generate_otp()
            UserOTP.objects.create(user=user, otp=otp)
            transaction.on_commit(lambda: send_otp_email.delay(user.username, user.email, str(otp)))
            return True
        except IntegrityError:
            return False

    @staticmethod
    @transaction.atomic
    def verify_otp(otp: str):
        try:
            obj_otp = UserOTP.objects.select_for_update().get(
                otp=otp,
                is_used=False,
            )
        except UserOTP.DoesNotExist:
            return False
        if obj_otp.created_at < timezone.localtime(timezone.now() - timedelta(minutes=5)):
            return False
        obj_otp.is_used = True
        obj_otp.save(update_fields=["is_used"])
        obj_otp.user.is_active = True
        obj_otp.user.save(update_fields=["is_active"])
        return True

    @staticmethod
    def update_profile(user: CustomUser, data, files):
        form = None
        from .forms import ProfileForm
        form = ProfileForm(data, files, instance=user)
        if form.is_valid():
            form.save()
            return True, form
        return False, form

    @staticmethod
    def create_lesson(teacher: CustomUser, title: str, description: str = ""):
        if teacher.role != 'teacher':
            return None
        return Lesson.objects.create(
            teacher=teacher,
            title=title,
            description=description,
        )

    @staticmethod
    @transaction.atomic
    def mark_attendance(lesson: Lesson, present_student_ids):
        students = CustomUser.objects.filter(role='student')
        present_ids_set = set(str(sid) for sid in present_student_ids)
        for student in students:
            Attendance.objects.update_or_create(
                lesson=lesson,
                student=student,
                defaults={'is_present': str(student.id) in present_ids_set},
            )