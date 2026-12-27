from rest_framework import serializers
from .models import StudentProfile, InternshipRequest
from accounts.models import CustomUser

class StudentProfileSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all(),
        write_only=True
    )

    full_name = serializers.CharField(
        source='user.get_full_name',
        read_only=True
    )
    email = serializers.EmailField(
        source='user.email',
        read_only=True
    )

    class Meta:
        model = StudentProfile
        fields = [
            'id',
            'user',
            'student_id',
            'full_name',
            'email',
            'gpa',
            'major'
        ]

    def validate_gpa(self, value):
        if value < 2.00:
            raise serializers.ValidationError(
                "GPA must be at least 2.00 to apply for an internship."
            )
        return value


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = serializers.PrimaryKeyRelatedField(read_only=True)

    student_detail = StudentProfileSerializer(
        source='student'
    )

    class Meta:
        model = InternshipRequest
        fields = [
            'id',
            'student',
            'student_detail',
            'company_name',
            'position',
            'start_date',
            'end_date',
            'status',
            'created_at'
        ]
        read_only_fields = ['status', 'created_at']

    def create(self, validated_data):
        student_data = validated_data.pop('student')

        user = student_data.pop('user')

        if StudentProfile.objects.filter(user=user).exists():
            raise serializers.ValidationError({
                'student_detail': 'This user already has a student profile.'
            })

        student = StudentProfile.objects.create(
            user=user,
            **student_data
        )

        internship_request = InternshipRequest.objects.create(
            student=student,
            **validated_data
        )

        return internship_request

    def update(self, instance, validated_data):
        student_data = validated_data.pop('student', None)

        if student_data:
            user = student_data.pop('user', instance.student.user)

            if user != instance.student.user:
                raise serializers.ValidationError({
                    'student_detail': 'Cannot change the student of an existing profile.'
                })

            for attribute, value in student_data.items():
                setattr(instance.student, attribute, value)

            instance.student.save()

        for attribute, value in validated_data.items():
            setattr(instance, attribute, value)

        instance.save()

        return instance

    def validate(self, data):
        start_date = data.get(
            'start_date',
            getattr(self.instance, 'start_date', None)
        )
        end_date = data.get(
            'end_date',
            getattr(self.instance, 'end_date', None)
        )

        if start_date and end_date and end_date <= start_date:
            raise serializers.ValidationError({
                'end_date': 'End date must be strictly after the start date.'
            })

        return data
