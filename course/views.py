from django.shortcuts import get_object_or_404
from rest_framework import viewsets, serializers
import requests
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from course.tasks import download_audio

from .models import (
    Assignment,
    CodeSubmission,
    Enrollment,
    Module,
    Lesson,
    Problem,
    Submission,
    TestCase,
    TestCaseResult,
    Video,
    Course,
    YoutubeVideo,
)
from .serializers import (
    AssignmentSerializer,
    CodeSubmissionSerializer,
    ModuleSerializer,
    LessonSerializer,
    ProblemSerializer,
    SubmissionSerializer,
    TestCaseResultSerializer,
    TestCaseSerializer,
    VideoSerializer,
    CourseSerializer,
    EnrollmentSerializer,
    YoutubeVideoSerializer,
)
from rest_framework.permissions import IsAuthenticated, IsAdminUser


class CourseViewSet(viewsets.ModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer


class ModuleViewSet(viewsets.ModelViewSet):
    queryset = Module.objects.all()
    serializer_class = ModuleSerializer


class LessonViewSet(viewsets.ModelViewSet):
    queryset = Lesson.objects.all()
    serializer_class = LessonSerializer


class VideoViewSet(viewsets.ModelViewSet):
    queryset = Video.objects.all()
    serializer_class = VideoSerializer


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)  # Auto-assign logged-in student


class AssignmentViewSet(viewsets.ModelViewSet):
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer


class SubmissionViewSet(viewsets.ModelViewSet):
    queryset = Submission.objects.all()
    serializer_class = SubmissionSerializer


class AIDetectionSerializer(serializers.Serializer):
    text = serializers.CharField()


class AIDetectionView(APIView):
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = AIDetectionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)

    # def post(self, request):
    #     serializer = AIDetectionSerializer(data=request.data)
    #     print(serializer)
    # if not serializer.is_valid():
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # text = serializer.validated_data["text"]

    # url = "https://api.gowinston.ai/v2/ai-content-detection"
    # headers = {
    #     "Authorization": "Bearer nw1g6s9vYmMq8B49AZslXHINV6WXV7KrPjHRHPvGbaf1d977",
    #     "Content-Type": "application/json"
    # }
    # payload = {"text": text}

    # try:
    #     res = requests.post(url, json=payload, headers=headers)
    #     res.raise_for_status()
    #     return Response(res.json(), status=res.status_code)
    # except requests.exceptions.RequestException as e:
    #     return Response(
    #         {"error": "Failed to reach Winston API", "details": str(e)},
    #         status=status.HTTP_502_BAD_GATEWAY
    #     )


from rest_framework.decorators import api_view


@api_view(["GET", "POST"])
def hello_world(request):
    if request.method == "POST":
        serializer = AIDetectionSerializer(data=request.data)
        print(serializer)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        text = serializer.validated_data["text"]

        url = "https://api.gowinston.ai/v2/ai-content-detection"
        headers = {
            "Authorization": "Bearer nw1g6s9vYmMq8B49AZslXHINV6WXV7KrPjHRHPvGbaf1d977",
            "Content-Type": "application/json",
        }
        payload = {"text": text}

        try:
            res = requests.post(url, json=payload, headers=headers)
            res.raise_for_status()
            return Response(res.json(), status=res.status_code)
        except requests.exceptions.RequestException as e:
            return Response(
                {"error": "Failed to reach Winston API", "details": str(e)},
                status=status.HTTP_502_BAD_GATEWAY,
            )
    return Response({"message": "Hello, world!"})


class YoutubeSummarization(APIView):

    def get(self, request, pk):
        yt = get_object_or_404(YoutubeVideo, pk=pk)
        serializer = YoutubeVideoSerializer(yt)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = YoutubeVideoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)


class ProblemViewSet(viewsets.ModelViewSet):
    queryset = Problem.objects.all().order_by("-created_at")
    serializer_class = ProblemSerializer

    def get_serializer_context(self):
        print(self.request.user.id)
        return {"user_id": self.request.user.id}


class TestCaseViewSet(viewsets.ModelViewSet):
    queryset = TestCase.objects.all()
    serializer_class = TestCaseSerializer


class CodeSubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = CodeSubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_serializer_context(self):
        return {"user_id": self.request.user.id}

    def get_queryset(self):
        return CodeSubmission.objects.filter(user=self.request.user)


class CodeSubmissionNestedViewSet(viewsets.ModelViewSet):
    serializer_class = CodeSubmissionSerializer

    def get_queryset(self):
        return CodeSubmission.objects.filter(
            problem=self.kwargs["problem_pk"], user=self.request.user
        )


class TestCaseResultViewSet(viewsets.ModelViewSet):
    queryset = TestCaseResult.objects.all()
    serializer_class = TestCaseResultSerializer
