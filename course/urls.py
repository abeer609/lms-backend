from django.urls import path, include
from rest_framework_nested import routers
from .views import AIDetectionView, CodeSubmissionNestedViewSet, CodeSubmissionViewSet, CourseViewSet, ModuleViewSet, LessonViewSet, ProblemViewSet, TestCaseResultViewSet, TestCaseViewSet, VideoViewSet, EnrollmentViewSet, AssignmentViewSet, SubmissionViewSet, hello_world,YoutubeSummarization

router = routers.DefaultRouter()
router.register(r'modules', ModuleViewSet)
router.register(r'lessons', LessonViewSet)
router.register(r'videos', VideoViewSet)
router.register(r'courses', CourseViewSet)
router.register(r'enrollments', EnrollmentViewSet)
router.register(r'assignments', AssignmentViewSet)
router.register(r'submissions', SubmissionViewSet)
router.register(r'problems', ProblemViewSet, basename="problem")
router.register(r'testcases', TestCaseViewSet, basename="testcase")
router.register(r'code-submissions', CodeSubmissionViewSet, basename="code-submission")
router.register(r"testcase-results", TestCaseResultViewSet, basename="testcase-result")

code_submission_router = routers.NestedSimpleRouter(router, 'problems', lookup='problem')
code_submission_router.register(r'code-submissions', CodeSubmissionNestedViewSet, basename="code-submission")




urlpatterns = [
    path("", include(router.urls)),
    path("", include(code_submission_router.urls)),
    path("ai-detection/", AIDetectionView.as_view(), name="ai-detection"),
    path("hello/", hello_world, name="ai-detection"),
    path("youtube/summarize/", YoutubeSummarization.as_view(), name='youtube-summary'),
    path("youtube/summarize/<int:pk>/", YoutubeSummarization.as_view(), name='youtube-summary-detail')
]
