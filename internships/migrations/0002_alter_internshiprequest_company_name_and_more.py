import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def create_student_profiles(apps, schema_editor):
    CustomUser = apps.get_model('accounts', 'CustomUser')
    StudentProfile = apps.get_model('internships', 'StudentProfile')

    users = list(CustomUser.objects.all().order_by('id'))

    used_ids = set()
    existing_ids = {
        user.student_id
        for user in users
        if user.student_id
    }

    for user in users:
        student_id = user.student_id

        if not student_id or student_id in used_ids:
            student_id = f"TEMP{user.id}"
            counter = 1

            while student_id in used_ids or student_id in existing_ids:
                student_id = f"T{user.id}{counter}"
                counter += 1

        used_ids.add(student_id)

        StudentProfile.objects.create(
            user_id=user.id,
            student_id=student_id,
            gpa=3.00,
            major=user.faculty or "Not Specified"
        )


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0003_customuser_role_delete_internshiprequest'),
        ('internships', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='internshiprequest',
            name='company_name',
            field=models.CharField(max_length=150),
        ),

        migrations.AlterField(
            model_name='internshiprequest',
            name='status',
            field=models.CharField(
                choices=[
                    ('PENDING', 'Pending Approval'),
                    ('APPROVED', 'Approved'),
                    ('REJECTED', 'Rejected'),
                ],
                default='PENDING',
                max_length=20,
            ),
        ),

        migrations.CreateModel(
            name='StudentProfile',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('student_id', models.CharField(max_length=20, unique=True)),
                ('gpa', models.DecimalField(decimal_places=2, max_digits=3)),
                ('major', models.CharField(max_length=100)),
                (
                    'user',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='student_profile',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),

        migrations.RunPython(
            create_student_profiles,
            migrations.RunPython.noop,
        ),

        migrations.AlterField(
            model_name='internshiprequest',
            name='student',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='internship_requests',
                to='internships.studentprofile',
            ),
        ),
    ]
