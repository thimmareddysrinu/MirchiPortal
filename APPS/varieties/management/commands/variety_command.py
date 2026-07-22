from django.core.management.base import BaseCommand
from ....ai_app.AI_Langchain.Variety.Lllm_calling import bulid_varietygarph

class Command(BaseCommand):
    help = "Fetch and populate MirchiVariety records using LangGraph + LLM"
    def handle(self, *args, **options):
        graph=bulid_varietygarph()
        result=graph.invoke({"raw_varieties": [], "saved_count": 0, "skipped_count": 0, "errors": []})
        self.stdout.write(self.style.SUCCESS(
            f"Saved: {result['saved_count']}, Skipped (already existed): {result['skipped_count']}"
        ))
        if result["errors"]:
            self.stdout.write(self.style.ERROR(f"Errors: {result['errors']}"))