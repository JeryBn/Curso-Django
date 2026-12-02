from rest_framework.authentication import SessionAuthentication, TokenAuthentication
from rest_framework.permissions import IsAuthenticated
from rest_framework.routers import APIRootView, DefaultRouter

from .views import ChoiceViewSet, ExamViewSet, QuestionViewSet

class QuizRootView(APIRootView):
    authentication_classes = [TokenAuthentication, SessionAuthentication]
    permission_classes = [IsAuthenticated]


class QuizRouter(DefaultRouter):
    APIRootView = QuizRootView


router = QuizRouter()
router.register("exams", ExamViewSet, basename="exam")
router.register("questions", QuestionViewSet, basename="question")

router.register("choices", ChoiceViewSet, basename="choice")

urlpatterns = router.urls
