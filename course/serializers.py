from rest_framework import serializers

from course.tasks import download_audio, start_pipeline
from .models import Assignment, CodeSubmission, Enrollment, Module, Lesson, Problem, Submission, TestCase, TestCaseResult, Video, Course, YoutubeVideo




class VideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Video
        fields = ["id", "thumbnail", "duration", "video"]

class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = ['id', 'title', 'description', 'lesson', 'attachment', 'due_date', 'created_at']

class ModuleLiteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = ["id", "title"] 



class LessonSerializer(serializers.ModelSerializer):
    video = VideoSerializer(required=False, allow_null=True, read_only=True)
    assignments = AssignmentSerializer(many=True, read_only=True)
    module = ModuleLiteSerializer(read_only=True)
    class Meta:
        model = Lesson
        fields = ["id", "title", "content", "module",  "video", "assignments"]


class ModuleSerializer(serializers.ModelSerializer):
    lessons = LessonSerializer(many=True, read_only=True)
    class Meta:
        model = Module
        fields = ["id", "title", "description", "lessons"]

class SimpleModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = ['id', 'title', 'description']

class CourseSerializer(serializers.ModelSerializer):
    modules = ModuleSerializer(read_only=True, many=True)
    class Meta:
        model = Course
        fields = ["id", "title", "banner",  "description", 'modules']

class EnrollmentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.username", read_only=True)
    module_title = serializers.CharField(source="module.title", read_only=True)

    class Meta:
        model = Enrollment
        fields = ["id", "student", "student_name", "course", "module_title", "enrolled_at"]



class SubmissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Submission
        fields = ['id', 'student', 'assignment', 'attachment', 'submitted_on']

class YoutubeVideoSerializer(serializers.ModelSerializer):
    class Meta:
        model = YoutubeVideo
        fields = ['id', 'url', 'summarized_text', 'status']
    
    def create(self, validated_data):
        obj = YoutubeVideo.objects.create(**validated_data)
        start_pipeline(obj.id)
        return obj
    
class TestCaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = TestCase
        fields = ["id", "problem", "stdin", "output"]

class TestCaseResultSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    submission = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = TestCaseResult
        fields = ["id", "submission", "test_case", "status", "status_display"]

class CodeSubmissionSerializer(serializers.ModelSerializer):
    testcase_results = TestCaseResultSerializer(many=True)
    user = serializers.PrimaryKeyRelatedField(read_only=True)
    class Meta:
        model = CodeSubmission
        fields = ["id", "problem", "user", "created_at",  "code", "testcase_results"]
    
    def create(self, validated_data):
        testcase_results = validated_data.pop('testcase_results')
        user_id = self.context.get('user_id')
        submission = CodeSubmission.objects.create(user_id=user_id, **validated_data)
        tcs = []
        for test_case in testcase_results:
            tcs.append(TestCaseResult(submission=submission, **test_case))
        TestCaseResult.objects.bulk_create(tcs)
        return submission


class ProblemSerializer(serializers.ModelSerializer):
    test_cases = TestCaseSerializer(many=True, read_only=True)
    code_submissions = serializers.SerializerMethodField()
    class Meta:
        model = Problem
        fields = ["id", "title", "description", "created_at", "test_cases", 'code_submissions']

    def get_code_submissions(self, obj):
            user_id = self.context.get("user_id")
            print("userId", user_id)
            if user_id:
                submission = obj.code_submissions.filter(user_id=user_id).last()
                return CodeSubmissionSerializer(submission).data
            return None


