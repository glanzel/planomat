from django.core.management.base import BaseCommand

from comparison.models import Answer, Economic, Question, UserAnswer


class Command(BaseCommand):
    help = "Create deterministic demo data for E2E tests."

    def handle(self, *args, **options):
        UserAnswer.objects.all().delete()
        Answer.objects.all().delete()
        Question.objects.all().delete()
        Economic.objects.all().delete()

        alpha = Economic.objects.create(name="Alpha", description="Alpha description")
        beta = Economic.objects.create(name="Beta", description="Beta description")

        question_1 = Question.objects.create(text="Frage E2E 1", description="Beschreibung 1")
        question_2 = Question.objects.create(text="Frage E2E 2", description="Beschreibung 2")

        Answer.objects.create(economic=alpha, question=question_1, answer="agree")
        Answer.objects.create(economic=alpha, question=question_2, answer="agree")
        Answer.objects.create(economic=beta, question=question_1, answer="disagree")
        Answer.objects.create(economic=beta, question=question_2, answer="neutral")

        self.stdout.write(self.style.SUCCESS("Seeded deterministic E2E data."))
