from django.test import TestCase
from django.urls import reverse

from .models import Answer, Economic, Question, UserAnswer


class ComparisonTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.alpha = Economic.objects.create(name="Alpha", description="Alpha description")
        cls.beta = Economic.objects.create(name="Beta", description="Beta description")
        cls.gamma = Economic.objects.create(name="Gamma", description="Gamma description")

        cls.question_1 = Question.objects.create(text="Frage eins?", description="Beschreibung eins")
        cls.question_2 = Question.objects.create(text="Frage zwei?", description="Beschreibung zwei")
        cls.question_3 = Question.objects.create(text="Frage drei?", description="Beschreibung drei")

        cls.questions = [cls.question_1, cls.question_2, cls.question_3]

        answers = [
            (cls.alpha, cls.question_1, "agree"),
            (cls.alpha, cls.question_2, "agree"),
            (cls.alpha, cls.question_3, "neutral"),
            (cls.beta, cls.question_1, "disagree"),
            (cls.beta, cls.question_2, "neutral"),
            (cls.beta, cls.question_3, "neutral"),
            (cls.gamma, cls.question_1, "disagree"),
            (cls.gamma, cls.question_2, "disagree"),
            (cls.gamma, cls.question_3, "agree"),
        ]
        for economic, question, answer in answers:
            Answer.objects.create(economic=economic, question=question, answer=answer)


class HealthzTests(TestCase):
    def test_healthz_returns_ok(self):
        response = self.client.get("/healthz")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.content, b"ok")


class PollTests(ComparisonTestCase):
    def test_start_poll_renders_first_question_and_sets_session_uuid(self):
        response = self.client.get(reverse("comparison:start_poll"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Frage eins?")
        self.assertIn("comparison_uuid", self.client.session)

    def test_save_poll_stores_answer_and_renders_next_question(self):
        url = reverse("comparison:save_poll", args=[0])
        response = self.client.post(url, {"question_id": self.question_1.id, "answer": "agree"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Frage zwei?")

        session_uuid = self.client.session["comparison_uuid"]
        user_answer = UserAnswer.objects.get(question=self.question_1, session_uuid=session_uuid)
        self.assertEqual(user_answer.answer, "agree")

    def test_save_poll_requires_fields(self):
        url = reverse("comparison:save_poll", args=[0])
        response = self.client.post(url, {"question_id": self.question_1.id})
        self.assertEqual(response.status_code, 400)

    def test_save_poll_last_question_redirects_to_results(self):
        url = reverse("comparison:save_poll", args=[2])
        response = self.client.post(url, {"question_id": self.question_3.id, "answer": "agree"})
        self.assertRedirects(response, reverse("comparison:results"))


class ResultsTests(ComparisonTestCase):
    def test_results_redirect_without_session(self):
        response = self.client.get(reverse("comparison:results"))
        self.assertRedirects(response, reverse("comparison:compare"))

    def test_results_redirect_without_user_answers(self):
        session = self.client.session
        session["comparison_uuid"] = "no-answers"
        session.save()

        response = self.client.get(reverse("comparison:results"))
        self.assertRedirects(response, reverse("comparison:compare"))

    def test_full_poll_flow_calculates_and_sorts_percentages(self):
        choices = ["agree", "agree", "neutral"]
        for nr, (question, choice) in enumerate(zip(self.questions, choices)):
            url = reverse("comparison:save_poll", args=[nr])
            response = self.client.post(url, {"question_id": question.id, "answer": choice})

        self.assertRedirects(response, reverse("comparison:results"))

        results = self.client.get(reverse("comparison:results"))
        self.assertEqual(results.status_code, 200)
        ordered = results.context["results"]
        self.assertEqual([item["economic"].name for item in ordered], ["Alpha", "Beta", "Gamma"])
        self.assertEqual([item["percentage"] for item in ordered], [100.0, 33.3, 0.0])
